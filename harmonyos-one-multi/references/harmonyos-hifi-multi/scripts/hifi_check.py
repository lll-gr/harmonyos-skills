# hifi_check.py —— 高保真 HTML 结构配平、DOM 形状与几何校验
#
# 用法: python hifi_check.py hifi-B01.html [hifi-B02.html ...] [--no-geo] [--facts facts.json]
# 判定: 逐文件输出「结构 OK」「几何 OK」且退出码 0 才通过。
#   结构层: div 开闭配平、多余闭合、未闭合残留、device-frame/screen-wrap/anno 父级错位。
#   几何层: 驱动系统 Edge/Chrome 无头渲染（--dump-dom 注入探针，零第三方依赖），逐设备框检测:
#     - 截断: 内容元素超出 device-ui 画布边界（状态栏等系统层除外）
#     - 遮挡: 同画布内两段文本矩形重叠超过小方面积的 20%
#     - 溢出: device-ui scrollHeight 超过画布高（内容被 overflow:hidden 静默裁切）
#     - 断点不一致: 同节内断点相同（按画布宽在 320/600/840/1440 处分为 xs/sm/md/lg/xl）的帧
#       结构指纹（元素数/文本叶数/图片数）不一致，说明同断点帧布局结构被画成了两样
#     - 断点间不一致: 同节各断点帧文本叶数不一致（带差异声明的帧转基线差分，不参与
#       本比对；断点:none 不算有效声明，该帧仍参与本比对）
#     - 基线差异: 非 sm 帧与同节 sm 基线帧比对——文本序列增删（条目/文本不可声明，
#       一律报告）、文本重排、整体限宽居中、居中的 max-width 限宽容器、多列栅格
#       容器增多；无 data-diff 声明、声明未覆盖本断点或断点:none 与实际不符时报告
#       （规则 16/18）。已声明的重排/几何差异输出摘要转核对表，不判失败
#     - 声明未兑现: 帧声明了断点变更但与 sm 基线无实际差异（确无差异应声明 断点:none），
#       或声明 cols=N 但未检出多列容器
#     - 页签清单外差异: 推入页帧出现宿主页签文本组时报精确错误（需 --facts；未提供时
#       该文本按基线差异·文本增删报告）
#   源码映射层（--facts，纯静态断言）: 推入页帧内出现宿主页签文本组（≥3 个）报错；
#     帧内文案未在源码字面量/宿主页签/.anno 说明中找到出处时报错；
#     ForEach 条目数与帧内重复组不一致（可唯一对应时）报错（条目数不可声明豁免）；
#     源码含返回键而帧内未见返回元素输出核对提示。
#   未找到可用浏览器或指定 --no-geo 时跳过几何校验并打印提示，不阻断结构判定。
#   未提供 --facts 时跳过源码映射层与页签相关几何断言。
import html as html_mod
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser

VOID = {"meta", "br", "img", "hr", "input", "link"}

BROWSER_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "/usr/bin/chromium", "/usr/bin/chromium-browser", "/usr/bin/google-chrome",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]

PROBE = r"""
<script>
(function(){
  var TOL=2, out=[], SEC={}, CONTRAST_SEEN={}, FACTS=(window.__HIFI_FACTS__||{});
  function parseDiff(s){
    var d={list:[]};
    (s||'').split(';').forEach(function(p){
      p=p.replace(/^\s+|\s+$/g,'');
      if(!p)return;
      if(p.indexOf('@canvas:')===0){d.list.push({bp:'*',key:'canvas',val:p.slice(8),issue:''});return;}
      var mn=p.match(/^(?:([A-Za-z0-9_\-.]+)@)?(\*|xs|sm|md|lg|xl):none$/);
      if(mn){d.list.push({bp:mn[2],key:'none',val:'none',issue:mn[1]||''});return;}
      var m=p.match(/^(?:([A-Za-z0-9_\-.]+)@)?(\*|xs|sm|md|lg|xl):([^=]+?)=(.+)$/);
      if(m)d.list.push({bp:m[2],key:m[3],val:m[4],issue:m[1]||''});
    });
    return d;
  }
  function covers(d,bp){return d.list.some(function(e){return e.key!=='canvas'&&e.val!=='none'&&(e.bp===bp||e.bp==='*');});}
  function noneCover(d,bp){return d.list.some(function(e){return e.key!=='canvas'&&(e.bp===bp||e.bp==='*')&&e.val==='none';});}
  document.querySelectorAll('.device-frame').forEach(function(frame){
    var device=frame.getAttribute('data-device')||'?';
    var sec=frame.closest?frame.closest('section.hifi-page'):null;
    var page=sec?(sec.getAttribute('data-page')||'?'):'?';
    var chg=sec?(sec.getAttribute('data-changes')||''):'';
    var srcRaw=sec?(sec.getAttribute('data-source')||''):'';
    var srcBase=(srcRaw.split(/[\\\/]/).pop())||'';
    var ui=frame.querySelector('.device-ui');
    if(!ui)return;
    var uiRect=ui.getBoundingClientRect();
    var scale=uiRect.width/ui.offsetWidth||1;
    var W=ui.offsetWidth,H=ui.offsetHeight;
    function isStatusbar(el){while(el&&el!==frame){var c=(el.className||'').toString();if(c.indexOf('statusbar')>=0||c.indexOf('sb-')===0)return true;el=el.parentElement;}return false;}
    function directText(el){for(var i=0;i<el.childNodes.length;i++){var n=el.childNodes[i];if(n.nodeType===3&&n.textContent.trim())return true;}return false;}
    function scrollableAxis(cs,el){var ax=['overflowX','overflowY'];for(var i=0;i<ax.length;i++){var v=cs[ax[i]];if(v==='auto'||v==='scroll'||v==='overlay'){if(i===0&&el.scrollWidth>el.clientWidth+1)return true;if(i===1&&el.scrollHeight>el.clientHeight+1)return true;}}return false;}
    function inScrollCtx(el){
      var a=el.parentElement;
      while(a&&a!==ui){if(scrollableAxis(getComputedStyle(a),a))return true;a=a.parentElement;}
      return scrollableAxis(getComputedStyle(ui),ui);
    }
    function hasContent(el){
      if(el.tagName==='IMG')return true;
      if(directText(el))return true;
      var cs=getComputedStyle(el);
      if(cs.backgroundImage!=='none')return true;
      var bg=cs.backgroundColor;
      if(bg&&bg!=='rgba(0, 0, 0, 0)'&&bg!=='transparent')return true;
      if(parseFloat(cs.borderTopWidth)>0||parseFloat(cs.borderLeftWidth)>0)return true;
      return false;
    }
    function parseC(c){var m=c&&c.match&&c.match(/rgba?\(([^)]+)\)/);if(!m)return null;var p=m[1].split(',').map(parseFloat);return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1};}
    function lumC(c){var f=function(v){v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4);};return 0.2126*f(c.r)+0.7152*f(c.g)+0.0722*f(c.b);}
    function bgOf(el){
      var chain=[],a=el;
      while(a&&a!==frame){chain.push(a);a=a.parentElement;}
      var cur={r:255,g:255,b:255,a:1};
      for(var i=chain.length-1;i>=0;i--){
        var cs2=getComputedStyle(chain[i]);
        if(cs2.backgroundImage!=='none')return null;
        var bg=parseC(cs2.backgroundColor);
        if(bg&&bg.a>0){var na=bg.a+cur.a*(1-bg.a);cur={r:(bg.r*bg.a+cur.r*cur.a*(1-bg.a))/na,g:(bg.g*bg.a+cur.g*cur.a*(1-bg.a))/na,b:(bg.b*bg.a+cur.b*cur.a*(1-bg.a))/na,a:1};}
      }
      return cur;
    }
    function rgb2lab(r,g,b){
      var f=function(v){v/=255;return v>0.04045?Math.pow((v+0.055)/1.055,2.4):v/12.92;};
      var R=f(r),G=f(g),B=f(b);
      var x=(R*0.4124+G*0.3576+B*0.1805)/0.95047,y=R*0.2126+G*0.7152+B*0.0722,z=(R*0.0193+G*0.1192+B*0.9505)/1.08883;
      var g2=function(t){return t>0.008856?Math.cbrt(t):7.787*t+16/116;};
      var fx=g2(x),fy=g2(y),fz=g2(z);
      return [116*fy-16,500*(fx-fy),200*(fy-fz)];
    }
    function deltaE(c1,c2){
      var a=rgb2lab(c1.r,c1.g,c1.b),b=rgb2lab(c2.r,c2.g,c2.b);
      return Math.sqrt(Math.pow(a[0]-b[0],2)+Math.pow(a[1]-b[1],2)+Math.pow(a[2]-b[2],2));
    }
    function contrastOf(el){
      var cs2=getComputedStyle(el);
      var tc=parseC(cs2.color),bg=bgOf(el);
      if(!tc||!bg||tc.a<0.1)return null;
      if(tc.a<1){var na=tc.a+bg.a*(1-tc.a);tc={r:(tc.r*tc.a+bg.r*bg.a*(1-tc.a))/na,g:(tc.g*tc.a+bg.g*bg.a*(1-tc.a))/na,b:(tc.b*tc.a+bg.b*bg.a*(1-tc.a))/na,a:1};}
      return {dE:deltaE(tc,bg)};
    }
    function clippedInScroll(el){
      var a=el.parentElement;
      while(a&&a!==ui){
        if(scrollableAxis(getComputedStyle(a),a)){
          var r=a.getBoundingClientRect(), er=el.getBoundingClientRect(), tol=3;
          if(er.bottom>r.bottom+tol||er.top<r.top-tol||er.right>r.right+tol||er.left<r.left-tol)return true;
        }
        a=a.parentElement;
      }
      return false;
    }
    function vis(el){var cs=getComputedStyle(el);return cs.display!=='none'&&cs.visibility!=='hidden'&&parseFloat(cs.opacity||'1')>0.05;}
    var els=Array.prototype.filter.call(ui.querySelectorAll('*'),vis), texts=[], imgs=0;
    els.forEach(function(el){
      if(el.tagName==='IMG')imgs++;
      if(isStatusbar(el))return;
      var r=el.getBoundingClientRect();
      if(r.width<=0&&r.height<=0)return;
      var x=(r.left-uiRect.left)/scale, y=(r.top-uiRect.top)/scale, w=r.width/scale, h=r.height/scale;
      var over=[];
      if(x<-TOL)over.push('左'+(-x).toFixed(0));
      if(y<-TOL)over.push('上'+(-y).toFixed(0));
      if(x+w>W+TOL)over.push('右'+(x+w-W).toFixed(0));
      if(y+h>H+TOL)over.push('下'+(y+h-H).toFixed(0));
      if(over.length&&hasContent(el)&&!inScrollCtx(el)){
        out.push({p:page,c:chg,d:device,k:'截断',t:(el.className||el.tagName).toString().slice(0,40)+' 超出画布 '+over.join('/')+'px（无滚动容器，静默裁切）'});
      }
      if(directText(el)){
        texts.push({el:el,x:x,y:y,w:w,h:h});
        var ct=contrastOf(el);
        if(ct&&ct.dE<25){
          var seenKey=page+'||'+chg+'||'+el.textContent.trim().slice(0,12)+'||'+ct.dE.toFixed(0);
          if(!CONTRAST_SEEN[seenKey]){
            CONTRAST_SEEN[seenKey]=1;
            out.push({p:page,c:chg,d:'*',k:'对比度不足',t:'文本「'+el.textContent.trim().slice(0,12)+'」色差 ΔE '+ct.dE.toFixed(0)+'（<25），人眼难以辨识（各设备帧同）'});
          }
        }
      }
    });
    for(var i=0;i<texts.length;i++)for(var j=i+1;j<texts.length;j++){
      var a=texts[i],b=texts[j];
      if(a.el.contains(b.el)||b.el.contains(a.el))continue;
      if(clippedInScroll(a.el)||clippedInScroll(b.el))continue;
      var ix=Math.max(0,Math.min(a.x+a.w,b.x+b.w)-Math.max(a.x,b.x));
      var iy=Math.max(0,Math.min(a.y+a.h,b.y+b.h)-Math.max(a.y,b.y));
      if(ix>0&&iy>0){
        var inter=ix*iy, smaller=Math.min(a.w*a.h,b.w*b.h);
        if(smaller>0&&inter/smaller>0.2){
          out.push({p:page,c:chg,d:device,k:'遮挡',t:'文本「'+a.el.textContent.trim().slice(0,12)+'」与「'+b.el.textContent.trim().slice(0,12)+'」重叠'+Math.round(inter/smaller*100)+'%'});
        }
      }
    }
    if(ui.scrollHeight>H+TOL&&!scrollableAxis(getComputedStyle(ui),ui))out.push({p:page,c:chg,d:device,k:'溢出',t:'内容总高超出画布 '+(ui.scrollHeight-H).toFixed(0)+'px 且根容器不可滚动，被静默裁切'});
    if(W<=0)return; // 未取得有效画布宽度，不参与断点比较
    var bp=W<320?'xs':W<600?'sm':W<840?'md':W<1440?'lg':'xl';
    var key=page+'||'+chg;
    var annoEl=frame.querySelector('.anno');
    var diffRaw=annoEl?(annoEl.getAttribute('data-diff')||''):'';
    var DH=parseDiff(diffRaw);
    var seqArr=[],tl=Infinity,tr=-Infinity;
    texts.forEach(function(t){seqArr.push(t.el.textContent.trim().replace(/\s+/g,' '));tl=Math.min(tl,t.x);tr=Math.max(tr,t.x+t.w);});
    var sr=texts.length&&isFinite(tl)?(tr-tl)/W:1;
    var li=texts.length&&isFinite(tl)?tl:0, ri=texts.length&&isFinite(tl)?(W-tr):0;
    var gm=0, mw=false;
    els.forEach(function(el){
      var cs2=getComputedStyle(el);
      if(cs2.display==='grid'||cs2.display==='inline-grid'){
        var gt=cs2.gridTemplateColumns;
        if(gt&&gt!=='none'){var n=gt.split(/\s+/).filter(function(v){return parseFloat(v)>0;}).length;if(n>=2)gm++;}
      }
      var mv=parseFloat(cs2.maxWidth);
      if(!mw&&mv>0&&mv<W*0.95){
        var r2=el.getBoundingClientRect();
        var w2=r2.width/scale, cx=(r2.left-uiRect.left)/scale+w2/2;
        if(w2>=mv-1&&w2<W*0.93&&Math.abs(cx-W/2)<=4&&(el.querySelector('div,ul,li,p,span,img')||directText(el)))mw=true;
      }
    });
    (SEC[key]=SEC[key]||[]).push({dev:device,bp:bp,el:els.length,tx:texts.length,im:imgs,dh:DH,
      seqArr:seqArr,seq:seqArr.join('\u00b6'),sr:+sr.toFixed(3),gm:gm,mw:mw,
      cg:!!(texts.length&&sr<0.85&&Math.abs(li-ri)<=6),srcBase:srcBase});
    out.push({p:page,c:chg,d:device,k:'__fp',t:els.length+'|'+texts.length+'|'+imgs});
  });
  Object.keys(SEC).forEach(function(key){
    var fs=SEC[key];
    var groups={};
    fs.forEach(function(f){(groups[f.bp]=groups[f.bp]||[]).push(f);});
    Object.keys(groups).forEach(function(bp){
      var g=groups[bp];
      if(g.length<2)return;
      var a=g[0];
      for(var i=1;i<g.length;i++){
        var b=g[i];
        if(a.el!==b.el||a.tx!==b.tx||a.im!==b.im){
          out.push({p:key.split('||')[0],c:key.split('||')[1],d:bp,k:'断点不一致',t:'同节 '+bp+' 帧（'+g.map(function(x){return x.dev;}).join(' 与 ')+'）结构不一致: 元素 '+g.map(function(x){return x.el;}).join('/')+'，文本 '+g.map(function(x){return x.tx;}).join('/')+'，图片 '+g.map(function(x){return x.im;}).join('/')});
        }
      }
    });
    var plain=fs.filter(function(f){return !covers(f.dh,f.bp);});
    var txs={};
    plain.forEach(function(f){txs[f.tx]=1;});
    if(Object.keys(txs).length>1){
      out.push({p:key.split('||')[0],c:key.split('||')[1],d:'*',k:'断点间不一致',t:'同节各断点帧文本叶数不一致（区块/条目被增删）: '+plain.map(function(f){return f.dev+':'+f.tx;}).join(' ')+'；带差异声明的帧转基线差分（断点:none 帧仍参与本比对）'});
    }
    var sm=null;
    for(var i=0;i<fs.length;i++){if(fs[i].bp==='sm'){sm=fs[i];break;}}
    if(!sm)return;
    fs.forEach(function(f){
      if(f.bp==='sm')return;
      var added=[],removed=[];
      f.seqArr.forEach(function(t){if(sm.seqArr.indexOf(t)<0)added.push(t);});
      sm.seqArr.forEach(function(t){if(f.seqArr.indexOf(t)<0)removed.push(t);});
      var reordered=!added.length&&!removed.length&&f.seq!==sm.seq;
      var geom=[];
      if(f.cg&&(sm.sr-f.sr)>0.12)geom.push('整体限宽居中（文本占画布 '+(f.sr*100).toFixed(0)+'%，sm 基线 '+(sm.sr*100).toFixed(0)+'%）');
      if(f.mw)geom.push('检出居中的 max-width 限宽容器');
      if(f.gm>sm.gm)geom.push('多列栅格容器 '+f.gm+' 个 > sm 基线 '+sm.gm+' 个');
      var cov=covers(f.dh,f.bp);
      var covBps=f.dh.list.filter(function(e){return e.key!=='canvas';}).map(function(e){return e.bp;}).join('/')||'无';
      var pk=key.split('||')[0],ck=key.split('||')[1];
      if(!added.length&&!removed.length&&!reordered&&!geom.length){
        if(cov)
          out.push({p:pk,c:ck,d:f.dev,k:'声明未兑现',t:'帧声明了断点变更（覆盖 '+covBps+'），但与 sm 基线无实际差异；确无差异应声明 '+f.bp+':none（规则 18）'});
        else if(noneCover(f.dh,f.bp))
          out.push({p:pk,c:ck,d:f.dev,k:'__diffsum',t:'显式声明 '+f.bp+':none（无差异）→ 转核对表：确认方案无该断点变更'});
        return;
      }
      var dsc=[];
      if(added.length)dsc.push('新增文本: '+added.slice(0,6).join('、'));
      if(removed.length)dsc.push('缺失文本: '+removed.slice(0,6).join('、'));
      if(reordered)dsc.push('文本重排');
      dsc=dsc.concat(geom);
      var cd=f.dh.list.filter(function(e){return (e.bp===f.bp||e.bp==='*')&&e.key==='cols'&&parseInt(e.val,10)>=2;});
      if(cd.length&&f.gm===0)
        out.push({p:pk,c:ck,d:f.dev,k:'声明未兑现',t:'声明 '+f.bp+':cols='+cd[0].val+' 但帧内未检出多列容器（规则 18）'});
      if(added.length||removed.length){
        var fk=FACTS[f.srcBase];
        var ghost=[];
        if(fk&&fk.kind==='push'&&fk.hostTabs&&fk.hostTabs.length){
          ghost=added.concat(removed).filter(function(t){return fk.hostTabs.indexOf(t)>=0;});
        }
        if(ghost.length>=3){
          out.push({p:pk,c:ck,d:f.dev,k:'页签清单外差异',t:'推入页帧出现宿主页签文本——'+ghost.join('、')+'；推入页不画宿主页签，条目/文本增删不可声明（规则 16/18 / 外壳）'});
        } else {
          out.push({p:pk,c:ck,d:f.dev,k:'基线差异',t:'与 sm 基线存在文本增删——'+dsc.join('；')+'；条目数与文本内容跨断点必须一致、不可声明（规则 16/18）'});
        }
        return;
      }
      if(!f.dh.list.length){
        out.push({p:pk,c:ck,d:f.dev,k:'基线差异',t:'与 sm 基线存在清单外差异——'+dsc.join('；')+'；无 data-diff 声明（规则 18）'});
      } else if(!cov){
        if(noneCover(f.dh,f.bp))
          out.push({p:pk,c:ck,d:f.dev,k:'基线差异',t:'与 sm 基线存在差异——'+dsc.join('；')+'；声明 '+f.bp+':none 与实际不符（确无差异才用 none，有差异须声明具体变更，规则 18）'});
        else
          out.push({p:pk,c:ck,d:f.dev,k:'基线差异',t:'与 sm 基线存在差异——'+dsc.join('；')+'；声明仅覆盖 ['+covBps+']，未覆盖本断点 '+f.bp+'（规则 18）'});
      } else {
        out.push({p:pk,c:ck,d:f.dev,k:'__diffsum',t:'差异已声明（覆盖 '+f.bp+'）: '+dsc.join('；')+' → 转核对表：核对声明与实际差异的对应关系'});
      }
    });
  });
  var pre=document.createElement('pre');
  pre.id='__hifi_geo_result__';
  pre.textContent=JSON.stringify(out);
  document.body.appendChild(pre);
})();
</script>
"""


class Shape(HTMLParser):
    """DOM 形状断言：骨架契约要求的父子关系见 references/hifi-html.md。"""

    def __init__(self):
        super().__init__()
        self.stack = []
        self.errors = []

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        cls = (dict(attrs).get("class") or "").split()
        if tag == "div" and cls:
            parent = " ".join(self.stack[-1][1]) if self.stack else ""
            if "device-frame" in cls and parent != "compare":
                self.errors.append("device-frame 父级=%s" % (parent or "非 compare"))
            if "screen-wrap" in cls and parent != "device-frame":
                self.errors.append("screen-wrap 父级=%s" % (parent or "非 device-frame"))
            if "anno" in cls and parent != "device-frame":
                self.errors.append("anno 父级=%s" % (parent or "非 device-frame"))
        self.stack.append((tag, cls))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not any(t == tag for t, _ in self.stack):
            self.errors.append("多余闭合 </%s>" % tag)
            return
        while self.stack and self.stack[-1][0] != tag:
            self.stack.pop()
        self.stack.pop()


class Doc(HTMLParser):
    """DOM 采集器（源码映射层用）：骨架错误 + 节/帧的声明、文案、类名与重复组。"""

    def __init__(self):
        super().__init__()
        self.stack = []
        self.errors = []
        self.sections = []
        self.cur_sec = None
        self.cur_frame = None
        self.sec_pos = None
        self.frame_pos = None
        self.ui_pos = None
        self.anno_pos = None

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        d = dict(attrs)
        cls = (d.get("class") or "")
        if tag == "div":
            parent = " ".join(self.stack[-1][1]) if self.stack else ""
            cl = cls.split()
            if "device-frame" in cl and parent != "compare":
                self.errors.append("device-frame 父级=%s" % (parent or "非 compare"))
            if "screen-wrap" in cl and parent != "device-frame":
                self.errors.append("screen-wrap 父级=%s" % (parent or "非 device-frame"))
            if "anno" in cl and parent != "device-frame":
                self.errors.append("anno 父级=%s" % (parent or "非 device-frame"))
        self.stack.append([tag, cls])
        pos = len(self.stack)
        cl = cls.split()
        if tag == "section" and "hifi-page" in cl:
            self.cur_sec = {"page": d.get("data-page") or "?", "source": d.get("data-source") or "",
                            "changes": d.get("data-changes") or "", "frames": []}
            self.sections.append(self.cur_sec)
            self.sec_pos = pos
        if self.cur_sec is not None and tag == "div" and "device-frame" in cl:
            self.cur_frame = {"device": d.get("data-device") or "?", "diff": d.get("data-diff") or "",
                              "anno": "", "texts": [], "classes": set(), "groups": {}}
            self.cur_sec["frames"].append(self.cur_frame)
            self.frame_pos = pos
        if self.cur_frame is not None and tag == "div" and "anno" in cl:
            self.anno_pos = pos
        if self.cur_frame is not None and tag == "div" and "device-ui" in cl:
            self.ui_pos = pos
        if self.cur_frame is not None and self.ui_pos is not None:
            for c in cl:
                if c:
                    self.cur_frame["classes"].add(c)
            if len(self.stack) >= 2:
                gkey = (len(self.stack) - 1, cls)
                g = self.cur_frame["groups"]
                g[gkey] = g.get(gkey, 0) + 1

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not any(s[0] == tag for s in self.stack):
            self.errors.append("多余闭合 </%s>" % tag)
            return
        while self.stack and self.stack[-1][0] != tag:
            self.stack.pop()
        self.stack.pop()
        n = len(self.stack)
        if self.ui_pos is not None and n < self.ui_pos:
            self.ui_pos = None
        if self.anno_pos is not None and n < self.anno_pos:
            self.anno_pos = None
        if self.frame_pos is not None and n < self.frame_pos:
            self.cur_frame = None
            self.frame_pos = None
            self.ui_pos = None
            self.anno_pos = None
        if self.sec_pos is not None and n < self.sec_pos:
            self.cur_sec = None
            self.sec_pos = None

    def handle_data(self, data):
        if self.cur_frame is None:
            return
        if self.anno_pos is not None:
            self.cur_frame["anno"] += data
            return
        if self.ui_pos is None or not self.stack:
            return
        top_tag, top_cls = self.stack[-1]
        if top_tag in ("style", "script"):
            return
        if "statusbar" in top_cls or any(c.startswith("sb-") for c in top_cls.split()):
            return
        t = " ".join(data.split())
        if t:
            self.cur_frame["texts"].append(t)


def load_facts(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def facts_ctx(facts):
    """供几何探针注入的精简上下文：data-source 文件名 → {kind, hostTabs}。"""
    ctx = {}
    for p in facts.get("pages", []):
        base = p.get("base") or ""
        if base:
            ctx[base] = {"kind": (p.get("shell") or {}).get("kind") or "unknown",
                         "hostTabs": facts.get("hostTabs") or []}
    return ctx


NUMERIC_TXT = re.compile(r"^[\d:%.\s]+$")


def facts_static(paths, facts):
    """源码映射层静态断言。返回 (issues, hints, unmatched)。"""
    pages = {}
    for p in facts.get("pages", []):
        if p.get("base"):
            pages[p["base"]] = p
    host_tabs = list(facts.get("hostTabs") or [])
    issues, hints, unmatched = [], [], set()
    for path in paths:
        try:
            src = open(path, encoding="utf-8").read()
        except OSError:
            continue
        doc = Doc()
        doc.feed(src)
        doc.close()
        for sec in doc.sections:
            base = os.path.basename(sec["source"].replace("\\", "/")) if sec["source"] else ""
            fp = pages.get(base)
            if not fp:
                unmatched.add(sec["page"])
                continue
            kind = (fp.get("shell") or {}).get("kind") or "unknown"
            allowed = set(t.get("t", "") for t in fp.get("texts", []))
            allowed |= set(fp.get("srcTexts") or [])
            allowed |= set(host_tabs)
            fes = [f for f in fp.get("foreach", []) if f.get("count") is not None]
            has_back = any(l.get("kind") == "back" for l in fp.get("leaves", [])) or fp.get("titlebarHasBack")
            for fr in sec["frames"]:
                anno = " ".join(fr["anno"].split())
                texts, seen = [], set()
                for t in fr["texts"]:
                    if t not in seen:
                        seen.add(t)
                        texts.append(t)
                label = "节=%s | 设备=%s" % (sec["page"], fr["device"])
                if kind == "push":
                    hit = sorted(set(t for t in texts if t in host_tabs))
                    if len(hit) >= 3:
                        issues.append("%s] 外壳-页签: 推入页帧出现宿主页签文本组——%s（推入页不画宿主页签）"
                                      % (label, "、".join(hit)))
                unknown = [t for t in texts
                           if t not in allowed
                           and len(t) > 2
                           and not NUMERIC_TXT.match(t)
                           and t not in anno]
                if unknown:
                    more = "等" if len(unknown) > 6 else ""
                    issues.append("%s] 文案出处: 帧内文案未在源码字面量/宿主页签/差异声明/.anno 说明中找到出处——%s%s"
                                  % (label, "、".join(unknown[:6]), more))
                if fes:
                    cand = sorted({c for (_, cls), c in fr["groups"].items() if c >= 2 and cls}, reverse=True)
                    if cand:
                        if (len(fes) == 1 and len(cand) == 1 and cand[0] != fes[0]["count"]):
                            issues.append("%s] 条目数: 源码 ForEach 条目 %s，帧内同类重复组 %s（条目数不可声明豁免）"
                                          % (label, fes[0]["count"], cand[0]))
                        else:
                            hints.append("%s] 条目数核对: 源码条目 %s，帧内重复组 %s（人工核对）"
                                         % (label, [f["count"] for f in fes], cand[:4]))
                if has_back and kind not in ("tab-root", "host-tabs"):
                    blob = " ".join(fr["classes"]) + " " + " ".join(texts)
                    if not re.search(r"back|chevron|返回|arrow[_\-]?left|‹|←", blob, re.I):
                        hints.append("%s] 叶子核对: 源码含返回键/标题栏返回，帧内未见返回元素（人工核对）" % label)
    return issues, hints, unmatched


def find_browser():
    for p in BROWSER_CANDIDATES:
        if os.path.isfile(p):
            return p
    for name in ("msedge", "chrome", "chromium", "google-chrome"):
        w = shutil.which(name)
        if w:
            return w
    return None


def dump_dom(browser, url):
    base = [browser, "--disable-gpu", "--disable-extensions", "--no-first-run",
            "--virtual-time-budget=5000", "--dump-dom", url]
    for extra in ("--headless=new", "--headless"):
        try:
            r = subprocess.run(base[:1] + [extra] + base[1:], capture_output=True, timeout=90)
            if r.returncode == 0 and r.stdout:
                return r.stdout.decode("utf-8", "replace")
        except Exception:
            continue
    return None


def geo_check(paths, facts_doc=None):
    """返回 {path: [issue,...]}；None 表示跳过（无浏览器）。
    含跨文件比对：同名 data-page 在多个文件中同设备指纹不一致时报「跨文件同页不一致」。
    提供 facts_doc 时注入精简上下文，供页签相关几何断言使用。"""
    browser = find_browser()
    if not browser:
        print("几何校验跳过: 未找到 Edge/Chrome（可用 --no-geo 显式跳过）")
        return None
    inject = ""
    if facts_doc is not None:
        inject = "<script>window.__HIFI_FACTS__=%s;</script>" % json.dumps(facts_ctx(facts_doc), ensure_ascii=False)
    results = {}
    fp_map = {}
    for path in paths:
        src = open(path, encoding="utf-8").read()
        fd, tmp = tempfile.mkstemp(suffix=".geo.html", dir=os.path.dirname(os.path.abspath(path)) or ".")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(src.replace("</body>", inject + PROBE + "</body>", 1) if "</body>" in src else src + inject + PROBE)
            dom = dump_dom(browser, "file:///" + os.path.abspath(tmp).replace("\\", "/"))
            issues = []
            if dom:
                m = re.search(r'<pre id="__hifi_geo_result__">(.*?)</pre>', dom, re.S)
                if m:
                    try:
                        issues = json.loads(html_mod.unescape(m.group(1)))
                    except Exception:
                        issues = [{"p": "?", "c": "", "d": "?", "k": "脚本", "t": "探针结果解析失败"}]
            else:
                issues = [{"p": "?", "c": "", "d": "?", "k": "脚本", "t": "无头浏览器未返回渲染结果"}]
            fps = [i for i in issues if i.get("k") == "__fp"]
            issues = [i for i in issues if i.get("k") != "__fp"]
            fname = os.path.basename(path)
            for fp in fps:
                key = (fp["p"], fp["d"])
                if key in fp_map:
                    prev_file, prev_v = fp_map[key]
                    if prev_v != fp["t"]:
                        issues.append({"p": fp["p"], "c": "", "d": fp["d"], "k": "同页不一致",
                                       "t": "与 %s 中同名节指纹不一致（元素|文本|图片 %s vs %s）；同页各节必须同一目标态与同一 data-page 标识" % (prev_file, prev_v, fp["t"])})
                else:
                    fp_map[key] = (fname, fp["t"])
            results[path] = issues
        finally:
            try:
                os.remove(tmp)
            except OSError:
                pass
    return results


def main(argv):
    no_geo = "--no-geo" in argv
    facts_doc = None
    if "--facts" in argv:
        i = argv.index("--facts")
        if i + 1 < len(argv) and not argv[i + 1].startswith("--"):
            try:
                facts_doc = load_facts(argv[i + 1])
            except (OSError, ValueError) as e:
                print("源码映射层跳过: facts 读取失败 %s" % e)
            del argv[i:i + 2]
        else:
            del argv[i]
    paths = [a for a in argv if not a.startswith("--")]
    failed = False
    for path in paths:
        src = open(path, encoding="utf-8").read()
        opens = len(re.findall(r"<div\b", src))
        closes = len(re.findall(r"</div>", src))
        errors = []
        if opens != closes:
            errors.append("div 开闭不配平: %d 开 / %d 闭" % (opens, closes))
        chk = Shape()
        chk.feed(src)
        chk.close()
        if chk.stack:
            errors.append("未闭合残留 %d 个" % len(chk.stack))
        errors += chk.errors
        hex8 = sorted(set(re.findall(r"#[0-9a-fA-F]{8}\b", src)))
        if hex8:
            errors.append("8位hex颜色 %d 种（CSS 按 RGBA 解析，与 ArkUI ARGB 语义相反，须转 rgba()）: %s"
                          % (len(hex8), " ".join(hex8[:5])))
        print("%s => %s" % (path, "; ".join(errors[:6]) if errors else "结构 OK"))
        failed = failed or bool(errors)

    if facts_doc is not None and paths:
        issues, hints, unmatched = facts_static(paths, facts_doc)
        if unmatched:
            print("源码映射提示: 节 %s 的 data-source 未匹配到 facts 页面（核对 --json 是否含该页）"
                  % "、".join(sorted(unmatched)))
        if issues:
            failed = True
            print("源码映射 => 问题 %d 处" % len(issues))
            for it in issues[:12]:
                print("  [%s" % it)
            if len(issues) > 12:
                print("  ... 其余 %d 处略" % (len(issues) - 12))
        else:
            print("源码映射 => OK")
        for h in hints[:10]:
            print("  [核对提示|%s" % h)
        if len(hints) > 10:
            print("  ... 其余 %d 条核对提示略" % (len(hints) - 10))

    if no_geo or not paths:
        return 1 if failed else 0

    geo = geo_check(paths, facts_doc)
    if geo is None:
        return 1 if failed else 0
    for path in paths:
        issues = geo.get(path, [])
        summ = [i for i in issues if i.get("k") == "__diffsum"]
        hard = [i for i in issues if i.get("k") != "__diffsum"]
        if not hard and not summ:
            print("%s => 几何 OK" % path)
            continue
        if hard:
            failed = True
            print("%s => 几何问题 %d 处" % (path, len(hard)))
        for it in hard[:10]:
            head = "  [节=%s" % it.get("p", "?")
            if it.get("c"):
                head += " | %s" % it["c"]
            head += " | 设备=%s] %s: %s" % (it.get("d", "?"), it.get("k", "?"), it.get("t", ""))
            print(head)
        if len(hard) > 10:
            print("  ... 其余 %d 处略" % (len(hard) - 10))
        if summ:
            print("%s => 带声明帧差异摘要 %d 条（转核对表，不判失败）" % (path, len(summ)))
            for it in summ[:8]:
                head = "  [节=%s" % it.get("p", "?")
                if it.get("c"):
                    head += " | %s" % it["c"]
                head += " | 设备=%s] %s" % (it.get("d", "?"), it.get("t", ""))
                print(head)
            if len(summ) > 8:
                print("  ... 其余 %d 条摘要略" % (len(summ) - 8))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
