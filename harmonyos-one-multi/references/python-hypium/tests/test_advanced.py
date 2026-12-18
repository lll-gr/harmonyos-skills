import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from test_runtime import runtime

advanced = runtime._advanced

class AdvancedTests(unittest.TestCase):
    def setUp(self):
        # Shape/rotation tests isolate screen readiness; screen_control has its own tests.
        screen_patch = patch.object(runtime._screen, "ensure_screen_awake", return_value={"woke": False})
        screen_patch.start()
        self.addCleanup(screen_patch.stop)

    def test_stop_app_targets_selected_device_and_propagates_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops = self.ops(tmp)
            ops.device_sn = "authorized"
            ops.app_package = "test.bundle"
            with patch("subprocess.run", return_value=Mock(returncode=0, stdout="", stderr="")) as run:
                self.assertTrue(ops.stop_app())
                self.assertEqual(run.call_args.args[0], ["hdc", "-t", "authorized", "shell", "aa", "force-stop", "test.bundle"])
                self.assertEqual(run.call_args.kwargs["timeout"], 15)
            with patch("subprocess.run", return_value=Mock(returncode=1, stdout="", stderr="failed")):
                with self.assertRaises(RuntimeError):
                    ops.stop_app()

    DMS_FULL = """PhysicalFoldStatus: FOLD_STATE_EXPAND_WITH_SECOND_EXPAND
DisplayFoldStatus: FOLD_STATE_EXPAND_WITH_SECOND_EXPAND
FoldLockStatus: UNLOCKED
DisplayOrientation: 3
Bounds<L,T,W,H>: 0, 0, 3184, 2232,
CurrentCreaseRects<X, Y, W, H>: [0, 1008, 2232, 150]
                              [0, 2122, 2232, 150]
LiveCreaseRects<X, Y, W, H>: [1008, 0, 150, 2232]
                           [2122, 0, 150, 2232]
"""
    RS = """screen[0]: id=0, powerStatus=POWER_STATUS_ON, render resolution=2232x3184
screen[1]: id=5, powerStatus=POWER_STATUS_OFF, render resolution=1140x2442
foldScreenIds_ size is 2"""

    def test_trifold_full_needs_no_calibration_and_survives_missing_rs(self):
        for rs in (self.RS, ""):
            with self.subTest(rs_available=bool(rs)), patch.object(advanced, "hdc_shell", return_value=rs), patch.object(advanced, "dms_dump", return_value=self.DMS_FULL):
                state, screens = runtime.query_fold_state("selected")
                self.assertEqual(state, "full")
                self.assertEqual(len(screens), 2 if rs else 0)

    def test_already_full_needs_no_control_calibration_or_mutation(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops=self.ops(tmp)
            ops.fold_state=Mock(return_value=("full",[]))
            ops.wake_device=Mock()
            with patch.object(advanced,"hdc_shell") as shell:
                self.assertTrue(ops.set_fold_state("full"))
            # v2.3.6：registry 未接时允许只读身份探测（param get），零控制/变更命令、零唤醒
            self.assertFalse(any('hidumper' in (c.args[1] if c.args and len(c.args)>1 else '') for c in shell.call_args_list))
            ops.wake_device.assert_not_called()
            ops.fold_state.return_value=("expanded",[])
            with patch.object(advanced,"hdc_shell") as shell:
                self.assertFalse(ops.set_fold_state("full"))
            self.assertFalse(any('hidumper' in (c.args[1] if c.args and len(c.args)>1 else '') for c in shell.call_args_list))

    def test_fold_query_preserves_normal_states_and_unknown(self):
        for physical, expected in [("FOLDED","folded"),("HALF_FOLD","half"),("EXPAND","expanded"),("NEW_UNKNOWN_STATE",None)]:
            with self.subTest(physical=physical), patch.object(advanced,"hdc_shell",return_value=""), patch.object(advanced,"dms_dump",return_value="PhysicalFoldStatus: "+physical):
                self.assertEqual(runtime.query_fold_state("selected")[0],expected)
        with patch.object(advanced,"hdc_shell",return_value=self.RS), patch.object(advanced,"dms_dump",return_value=""):
            self.assertEqual(runtime.query_fold_state("selected")[0],"expanded")

    def test_parse_original_trifold_state_and_both_crease_rects(self):
        state = runtime.parse_dms_state(self.DMS_FULL)
        self.assertEqual(state["physical_fold"],"FOLD_STATE_EXPAND_WITH_SECOND_EXPAND")
        self.assertEqual(state["display_fold"],state["physical_fold"])
        self.assertEqual(state["bounds"],(3184,2232))
        self.assertEqual(state["orientation"],3)
        self.assertEqual(state["live_crease_rects"],[(1008,0,150,2232),(2122,0,150,2232)])
        self.assertEqual(state["current_crease_rects"],[(0,1008,2232,150),(0,2122,2232,150)])
        self.assertTrue(all(value is None for value in runtime.parse_dms_state("").values()))

    def test_device_state_keeps_legacy_fields_and_adds_observations(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops=self.ops(tmp)
            ops.driver.get_display_size.return_value=(3184,2232)
            ops.driver.get_display_rotation.return_value="ROTATION_0"
            with patch.object(advanced,"hdc_shell",return_value=self.RS), patch.object(advanced,"dms_dump",return_value=self.DMS_FULL) as dump, patch.object(advanced,"density_for",return_value=480):
                state=ops.device_state()
            self.assertEqual(state["fold_state"],"full")
            self.assertEqual(state["density"],480)
            self.assertEqual(state["orientation"],"landscape")
            self.assertEqual(state["dms"]["live_crease_rects"][0],(1008,0,150,2232))
            dump.assert_called_once_with("chosen-device")
            ops.driver.set_display_rotation.assert_not_called()

    def test_runtime_api_device_state_row_pins_actual_keys(self):
        # 文档锚（B05 density 断链根因 = 文档键名错 → bot 照抄 → 整链静默）：
        # runtime-api.md 的 device_state 契约行必须逐键等于代码实测返回键；
        # densityDpi 是解析层正则口径（_RE_DENSITY），不是契约键。
        with tempfile.TemporaryDirectory() as tmp:
            ops = self.ops(tmp)
            ops.driver.get_display_size.return_value = (3184, 2232)
            ops.driver.get_display_rotation.return_value = "ROTATION_0"
            with patch.object(advanced, "hdc_shell", return_value=self.RS), \
                 patch.object(advanced, "dms_dump", return_value=self.DMS_FULL), \
                 patch.object(advanced, "density_for", return_value=480):
                state = ops.device_state()
        doc = (Path(__file__).resolve().parents[1] / "references" / "runtime-api.md"
               ).read_text(encoding="utf-8")
        row = next((ln for ln in doc.splitlines()
                    if ln.startswith("| `device_state()`")), None)
        self.assertIsNotNone(row, "runtime-api.md 缺 device_state 契约行")
        for key in sorted(state):
            self.assertIn(f"`{key}`", row)
        self.assertNotIn("densityDpi", row)


    def test_density_prefers_logical_dms_value(self):
        output = "DensityInCurResolution: 3.5\nDPI<X, Y>: 400.268, 405.145\nDensity: 2.75\r\n"
        with patch.object(advanced, "hdc_shell", return_value=output) as shell:
            self.assertEqual(advanced.read_density("selected"), 440)
        shell.assert_called_once_with("selected", ["hidumper", "-s", "DisplayManagerService", "-a", "-a"])

    def test_density_fallback_does_not_use_physical_dpi(self):
        for legacy in ("densityDpi[480]", "density=480"):
            with self.subTest(legacy=legacy), patch.object(advanced, "hdc_shell", side_effect=[
                "DPI<X, Y>: 400, 405\nDensityInCurResolution: 3.5", legacy,
            ]) as shell:
                self.assertEqual(advanced.read_density("selected"), 480)
                self.assertEqual(shell.call_args.args, ("selected", ["hidumper", "-s", "RenderService", "-a", "screen"]))

    def test_density_unknown_or_invalid_dms_falls_back(self):
        for output in ("", "Density: 0", "Density: -1", "Density: NaN", "Density: 2.75 garbage"):
            with self.subTest(output=output), patch.object(advanced, "hdc_shell", side_effect=[output, ""]):
                self.assertEqual(advanced.read_density("selected"), 0)

    def test_density_cache_uses_device_and_screen_size(self):
        with patch.object(advanced, "_DENSITY_CACHE", {}), patch.object(advanced, "read_density", side_effect=[440, 480, 320]) as read:
            self.assertEqual(advanced.density_for("a", 100, 200), 440)
            self.assertEqual(advanced.density_for("a", 200, 100), 440)
            self.assertEqual(advanced.density_for("a", 300, 200), 480)
            self.assertEqual(advanced.density_for("b", 100, 200), 320)
            self.assertEqual(read.call_count, 3)

    def ops(self, root, **kwargs):
        driver = Mock()
        driver.get_display_size.return_value = (1000, 2000)
        return runtime.HypiumOperations(driver, root, device_sn="chosen-device",
            app_package="chosen.bundle", app_ability="MainAbility", **kwargs)

    def test_restart_uses_selected_device_and_never_back(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops = self.ops(tmp)
            ops.require_visible = Mock(side_effect=[None, {"attributes": {}}])
            with patch.object(advanced.subprocess, "run", return_value=Mock(returncode=0, stdout="success", stderr="")) as run:
                self.assertTrue(ops.reset_to_home(home_anchor_text="Home", anchor_timeout=0))
            self.assertEqual(run.call_count, 2)
            self.assertEqual(run.call_args.args[0], ["hdc", "-t", "chosen-device", "shell", "aa", "force-stop", "chosen.bundle"])
            self.assertEqual(ops.driver.start_app.call_count, 2)
            ops.driver.start_app.assert_called_with("chosen.bundle", "MainAbility")
            ops.driver.press_key.assert_not_called()

    def test_scroll_stops_at_stall_and_is_bounded_on_infinite_feed(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops=self.ops(tmp); ops.swipe=Mock(return_value=True)
            ops._content_sig=Mock(return_value="same")
            seen=Mock()
            self.assertEqual(ops.scroll_to_edge("up", max_rounds=10, stable_n=2, on_screen=seen),2)
            self.assertEqual(seen.call_count,2)
            ops.swipe.reset_mock(); ops._content_sig=Mock(side_effect=["a","b","c","d"])
            self.assertEqual(ops.scroll_to_edge("up",max_rounds=3),3)
            self.assertEqual(ops.swipe.call_count,3)

    def test_verified_swipe_uses_anchor_and_bounds_retries(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops=self.ops(tmp); ops.find_scroll_bounds=Mock(return_value={"x1":0,"y1":100,"x2":1000,"y2":1800})
            ops._swipe_start_y=Mock(return_value=1500); ops._content_sig=Mock(return_value="same")
            ops._tree_text_bounds=Mock(side_effect=[(500,550),(450,500)])
            self.assertTrue(ops.swipe_verified("up",anchor="Card"))
            self.assertEqual(ops.driver.swipe.call_count,1)
            ops.driver.swipe.reset_mock(); ops._tree_text_bounds=Mock(return_value=(500,550))
            self.assertFalse(ops.swipe_verified("up",anchor="Card",max_tries=2))
            self.assertEqual(ops.driver.swipe.call_count,2)

    def test_registry_is_explicit_and_isolated(self):
        with tempfile.TemporaryDirectory() as tmp:
            a=Path(tmp)/"a.json"; b=Path(tmp)/"b.json"
            a.write_text(json.dumps({"fold_control":{"service_id":"123","per_device":{"chosen-device":{"args":{"folded":"-custom"}}}}}))
            b.write_text(json.dumps({"fold_control":{"service_id":"456"}}))
            self.assertEqual(runtime.load_fold_cmd_config("chosen-device",registry_path=a)[0],"123")
            self.assertEqual(runtime.load_fold_cmd_config("chosen-device",registry_path=b)[0],"456")
            self.assertEqual(runtime.load_fold_cmd_config("chosen-device")[0],"4607")
            ops=self.ops(tmp,device_registry_path=a); ops.fold_state=Mock(side_effect=[("expanded",[]),("folded",[])])
            with patch.object(advanced,"hdc_shell",return_value="accepted") as shell, patch.object(advanced,"dms_dump",return_value=""):
                self.assertTrue(ops.set_fold_state("folded",timeout=1))
            shell.assert_called_with("chosen-device",["hidumper","-s","123","-a","-custom"])
            self.assertTrue(ops._fold_switched)

    def test_per_device_prefers_model_key_over_sn(self):
        with tempfile.TemporaryDirectory() as tmp:
            reg=Path(tmp)/"reg.json"
            reg.write_text(json.dumps({"fold_control":{"service_id":"4607","per_device":{
                "FAKE-MODEL":{"args":{"half":"-lf"},
                              "extra_forms":{"expanded":{"arg":"-lf","bounds":[2128,2232]}},
                              "confirm_aliases":{"half":["expanded"]}},
                "legacy-sn":{"args":{"folded":"-old"}}}}}))
            with patch.object(advanced,"_device_model",return_value="FAKE-MODEL"):
                _,args=runtime.load_fold_cmd_config("any-sn",registry_path=reg)
                self.assertEqual(args["half"],"-lf")
                extra=runtime.load_extra_forms_config("any-sn",registry_path=reg)
                self.assertEqual(extra["expanded"],{"arg":"-lf","bounds":(2128,2232),"exclude_dms_class":[]})
                self.assertEqual(runtime.load_confirm_aliases("any-sn",registry_path=reg),{"half":["expanded"]})
                self.assertEqual(runtime.load_full_form_config("any-sn",registry_path=reg),None)
            with patch.object(advanced,"_device_model",return_value="UNKNOWN-MODEL"):
                _,args=runtime.load_fold_cmd_config("legacy-sn",registry_path=reg)
                self.assertEqual(args["folded"],"-old")

    def test_half_fold_requires_confirmed_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops=self.ops(tmp); ops.fold_state=Mock(side_effect=[("expanded",[]),("expanded",[])])
            with patch.object(advanced,"hdc_shell",return_value="accepted"),patch.object(advanced,"dms_dump",return_value=""):
                self.assertFalse(ops.set_fold_state("half",timeout=0))
            self.assertFalse(ops._fold_switched)

    def test_rotation_observation_and_policy_hook(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops=self.ops(tmp,device_kind="phone")
            self.assertTrue(ops._rotation_allowed("ROTATION_90"))
            ops._read_display_aspect=Mock(return_value=(False,2000,1000,{}))
            self.assertTrue(ops.try_rotate("ROTATION_90"))
            ops.driver.set_display_rotation_enabled.assert_not_called()
            with self.assertRaises(ValueError): ops.try_rotate("bad")
            ops._read_display_aspect=Mock(return_value=(True,1000,2000,{}))
            ops._rotation_allowed=Mock(return_value=False)
            self.assertFalse(ops.try_rotate("ROTATION_90"))
            ops.driver.set_display_rotation_enabled.assert_not_called()

    def test_unconfirmed_rotation_recheck_is_not_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops=self.ops(tmp,device_kind="tablet")
            ops._exec_rotation_step=Mock(side_effect=[([],False,2000,1000,{}),([],True,1000,2000,{})])
            ops._read_display_aspect=Mock(return_value=(None,0,0,{}))
            self.assertFalse(ops._rotation_table_path(False))

    XT2_OPEN_REG={"fold_control":{"service_id":"4607","per_device":{"chosen-device":{
        "full_form":{"arg":"-g","panel_dims":[2232,3184]},
        "extra_forms":{"folded":{"arg":"-m","bounds":[1140,2442]},
                       "expanded":{"arg":"-lf","bounds":[2128,2232]}}}}}}

    @staticmethod
    def _dms_full_open(size):
        return ("PhysicalFoldStatus: FOLD_STATE_EXPAND_WITH_SECOND_EXPAND\n"
                "DisplayOrientation: 0\nBounds<L,T,W,H>: 0, 0, %d, %d,\n"%size)

    def test_physically_full_open_reports_window_semantics(self):
        with tempfile.TemporaryDirectory() as tmp:
            reg=Path(tmp)/"reg.json";reg.write_text(json.dumps(self.XT2_OPEN_REG))
            for size,expected in [((1140,2442),"folded"),((2128,2232),"expanded"),
                                   ((2232,3184),"full"),((3184,2232),"full"),((1136,2232),"full")]:
                with self.subTest(size=size),patch.object(advanced,"hdc_shell",return_value=""),\
                     patch.object(advanced,"dms_dump",return_value=self._dms_full_open(size)):
                    self.assertEqual(advanced.query_device_form("chosen-device",registry_path=reg)["fold_state"],expected)

    def test_physically_full_open_without_full_form_config_stays_full(self):
        with tempfile.TemporaryDirectory() as tmp:
            reg=Path(tmp)/"reg.json"
            reg.write_text(json.dumps({"fold_control":{"per_device":{"chosen-device":{
                "extra_forms":{"folded":{"arg":"-m","bounds":[1140,2442]}}}}}}))
            with patch.object(advanced,"hdc_shell",return_value=""),\
                 patch.object(advanced,"dms_dump",return_value=self._dms_full_open((1140,2442))):
                self.assertEqual(advanced.query_device_form("chosen-device",registry_path=reg)["fold_state"],"full")

    def test_set_fold_state_accepts_display_window_on_physically_full_device(self):
        with tempfile.TemporaryDirectory() as tmp:
            reg=Path(tmp)/"reg.json";reg.write_text(json.dumps(self.XT2_OPEN_REG))
            ops=self.ops(tmp,device_registry_path=reg)
            ops.wake_device=Mock()
            def shell(sn,args,timeout=10):
                return "ok" if "-m" in args else ""
            with patch.object(advanced,"hdc_shell",side_effect=shell),\
                 patch.object(advanced,"dms_dump",side_effect=[self._dms_full_open((3184,2232)),
                                                              self._dms_full_open((1140,2442))]):
                self.assertTrue(ops.set_fold_state("folded",timeout=1))
            self.assertTrue(ops._fold_switched)


class FullFormDerivationTests(unittest.TestCase):
    """v2.3.5 full_form 运行时推导：三折分类门 + DMS PhyBounds 全面板（GRL-AL10 实证驱动）。
    门从「机型名单」换成「能力分类 + 读回验证」；双折防误判是推导的硬边界。
    v2.3.6：registry 缺席/不可读/字段缺失 → 回退内置 DEFAULT_TRIFOLD_KEYWORDS 安全网；
    字段显式空数组 = 人工关断。已接线 registry 路径行为零变化。"""

    DMS_M_G_WINDOW = ("PhysicalFoldStatus: EXPAND\n"
                      "FoldLockStatus: UNLOCKED\n"
                      "DisplayOrientation: 3\n"
                      "Bounds<L,T,W,H>: 0, 0, 3184, 2232,\n"
                      "PhyBounds<L,T,W,H>: 0, 0, 2232, 3184,\n")
    DMS_X5_EXPANDED = ("PhysicalFoldStatus: EXPAND\n"
                       "DisplayOrientation: 0\n"
                       "Bounds<L,T,W,H>: 0, 0, 2024, 2240,\n"
                       "PhyBounds<L,T,W,H>: 0, 0, 2024, 2240,\n")
    KEYWORD_REG = {"trifold_keywords": ["mate xt", "lap-al10"]}

    def _reg(self, tmp, payload):
        path = Path(tmp) / "reg.json"
        path.write_text(json.dumps(payload))
        return path

    def test_parse_dms_state_captures_phy_bounds(self):
        state = runtime.parse_dms_state(self.DMS_M_G_WINDOW)
        self.assertEqual(state["bounds"], (3184, 2232))
        self.assertEqual(state["phy_bounds"], (2232, 3184))
        self.assertIsNone(runtime.parse_dms_state("PhysicalFoldStatus: EXPAND\n")["phy_bounds"])

    def test_derived_full_form_uses_phy_bounds_and_default_arg(self):
        with tempfile.TemporaryDirectory() as tmp:
            reg = self._reg(tmp, self.KEYWORD_REG)
            with patch.object(advanced, "_device_name", return_value="HUAWEI Mate XT | ULTIMATE DESIGN"), \
                 patch.object(advanced, "_device_model", return_value="GRL-AL10"), \
                 patch.object(advanced, "dms_dump", return_value=self.DMS_M_G_WINDOW) as dump:
                cfg = runtime.load_full_form_config("derive-sn", registry_path=reg)
            self.assertEqual(cfg, {"arg": "-g", "panel_dims": (2232, 3184)})
            dump.assert_called_once_with("derive-sn")

    def test_unregistered_trifold_full_panel_window_reads_full(self):
        with tempfile.TemporaryDirectory() as tmp:
            reg = self._reg(tmp, self.KEYWORD_REG)
            with patch.object(advanced, "hdc_shell", return_value=""), \
                 patch.object(advanced, "dms_dump", return_value=self.DMS_M_G_WINDOW) as dump, \
                 patch.object(advanced, "_device_name", return_value="HUAWEI Mate XT | ULTIMATE DESIGN"), \
                 patch.object(advanced, "_device_model", return_value="GRL-AL10"):
                self.assertEqual(advanced.query_device_form("derive-sn", registry_path=reg)["fold_state"], "full")
            dump.assert_called_once()  # 推导复用查询链 DMS dump，零额外往返

    def test_dual_fold_expanded_never_derives_full(self):
        with tempfile.TemporaryDirectory() as tmp:
            reg = self._reg(tmp, self.KEYWORD_REG)
            for name, model in [("HUAWEI Mate X5", "ALT-AL10"), ("HUAWEI Pura X", "SFS-AL00")]:
                with self.subTest(name=name), \
                     patch.object(advanced, "hdc_shell", return_value=""), \
                     patch.object(advanced, "dms_dump", return_value=self.DMS_X5_EXPANDED), \
                     patch.object(advanced, "_device_name", return_value=name), \
                     patch.object(advanced, "_device_model", return_value=model):
                    # 双折展开态 Bounds==PhyBounds（内屏即全屏），无三折门会误读 full——安全钉
                    self.assertEqual(advanced.query_device_form("x5-sn", registry_path=reg)["fold_state"], "expanded")

    def test_registry_without_keywords_field_falls_back_but_dual_fold_refused(self):
        """v2.3.6 语义变更：registry 可读但 trifold_keywords 字段缺失 → 回退内置
        关键词探测营销名；双折不命中 → 推导拒绝保持，零 DMS dump、零开合命令。"""
        with tempfile.TemporaryDirectory() as tmp:
            reg = self._reg(tmp, {"fold_control": {"service_id": "4607"}})
            with patch.object(advanced, "hdc_shell") as shell, patch.object(advanced, "dms_dump") as dump, \
                 patch.object(advanced, "_device_name", return_value="HUAWEI Mate X5"), \
                 patch.object(advanced, "_device_model", return_value="ALT-AL10"):
                self.assertIsNone(runtime.load_full_form_config("nofield-sn", registry_path=reg))
            dump.assert_not_called()  # 三折门未过，零 DMS dump
            calls = [c for c in shell.call_args_list if c.args and len(c.args) > 1]
            # 允许的只有 param get（回退探测营销名/型号），零 hidumper 开合命令
            self.assertTrue(all(c.args[1][:2] == ['param', 'get'] for c in calls))

    def test_registered_tier1_wins_over_derivation(self):
        with tempfile.TemporaryDirectory() as tmp:
            reg = self._reg(tmp, {"fold_control": {"per_device": {"GRL-AL10": {"full_form": {"arg": "-g", "panel_dims": [2232, 3184]}}}},
                                  "trifold_keywords": ["mate xt"]})
            with patch.object(advanced, "_device_name", return_value="HUAWEI Mate XT | ULTIMATE DESIGN"), \
                 patch.object(advanced, "_device_model", return_value="GRL-AL10"), \
                 patch.object(advanced, "dms_dump", return_value=self.DMS_M_G_WINDOW) as dump:
                self.assertEqual(runtime.load_full_form_config("tier1-sn", registry_path=reg),
                                 {"arg": "-g", "panel_dims": (2232, 3184)})
            dump.assert_not_called()  # Tier 1 命中即零设备 IO

    def test_explicit_broken_full_form_stays_visible_not_derived(self):
        with tempfile.TemporaryDirectory() as tmp:
            reg = self._reg(tmp, {"fold_control": {"per_device": {"GRL-AL10": {"full_form": {"arg": "-g"}}}},
                                  "trifold_keywords": ["mate xt"]})
            with patch.object(advanced, "_device_model", return_value="GRL-AL10"), \
                 patch.object(advanced, "dms_dump") as dump:
                # 显式登记但 panel_dims 无效 → 不推导不掩盖，registry 错误保持可见
                self.assertIsNone(runtime.load_full_form_config("broken-sn", registry_path=reg))
            dump.assert_not_called()

    def test_set_fold_state_full_attempts_with_derived_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            reg = self._reg(tmp, self.KEYWORD_REG)
            driver = Mock()
            driver.get_display_size.return_value = (1000, 2000)
            ops = runtime.HypiumOperations(driver, tmp, device_sn="derive-sn", device_registry_path=reg)
            ops.wake_device = Mock()
            ops.wait = Mock()
            ops.fold_state = Mock(side_effect=[("expanded", []), ("expanded", []), ("full", [])])
            with patch.object(advanced, "_device_name", return_value="HUAWEI Mate XT | ULTIMATE DESIGN"), \
                 patch.object(advanced, "_device_model", return_value="GRL-AL10"), \
                 patch.object(advanced, "dms_dump", return_value=self.DMS_M_G_WINDOW), \
                 patch.object(advanced, "hdc_shell", return_value="ok") as shell:
                self.assertTrue(ops.set_fold_state("full", timeout=3))
            sent = [c.args[1] for c in shell.call_args_list if c.args and len(c.args) > 1]
            self.assertTrue(any("-g" in a for a in sent))
            self.assertTrue(ops._fold_switched)


class TrifoldFallbackTests(unittest.TestCase):
    """v2.3.6 registry 缺席安全网：内置 DEFAULT_TRIFOLD_KEYWORDS 回退 + 可见提示。
    核心语义：没递档案，三折 full 能力不归零；双折不误判；显式空数组关断。
    「registry 不可读」三分支（路径 None/文件缺失/JSON 损坏）+ 字段缺失 → 全走回退。"""

    DMS_M_G_WINDOW = FullFormDerivationTests.DMS_M_G_WINDOW
    DMS_X5_EXPANDED = FullFormDerivationTests.DMS_X5_EXPANDED

    def test_c1_builtin_keywords_without_registry(self):
        # C1：registry_path=None → 内置关键词生效（营销名/型号双路命中）+ 可见提示登记
        with patch.object(advanced, "_device_name", return_value="HUAWEI Mate XT | ULTIMATE DESIGN"), \
             patch.object(advanced, "_device_model", return_value="GRL-AL10"):
            self.assertTrue(advanced._is_trifold("fb1-sn", registry_path=None))
        self.assertIn("fb1-sn", advanced._FALLBACK_NOTICE_SHOWN)
        with patch.object(advanced, "_device_name", return_value="某平板"), \
             patch.object(advanced, "_device_model", return_value="LAP-AL10"):
            self.assertTrue(advanced._is_trifold("fb1b-sn", registry_path=None))  # 型号键命中

    def test_c2_no_registry_query_reads_full_panel_window_as_full(self):
        # C2：无 registry 整链查询——物理 EXPAND + G 全面板窗口 → full（那次会话的失败点赎罪）
        with patch.object(advanced, "hdc_shell", return_value=""), \
             patch.object(advanced, "dms_dump", return_value=self.DMS_M_G_WINDOW) as dump, \
             patch.object(advanced, "_device_name", return_value="HUAWEI Mate XT | ULTIMATE DESIGN"), \
             patch.object(advanced, "_device_model", return_value="GRL-AL10"):
            self.assertEqual(advanced.query_device_form("fb2-sn")["fold_state"], "full")
        dump.assert_called_once()  # 推导复用查询链 DMS dump，零额外往返

    def test_c3_no_registry_set_fold_state_full_derives_and_sends_g(self):
        # C3：无 registry 整链切换——set_fold_state('full') 真发 -g 且读回验证通过
        with tempfile.TemporaryDirectory() as tmp:
            driver = Mock()
            driver.get_display_size.return_value = (1000, 2000)
            ops = runtime.HypiumOperations(driver, tmp, device_sn="fb3-sn")  # 故意不传 device_registry_path
            ops.wake_device = Mock()
            ops.wait = Mock()
            ops.fold_state = Mock(side_effect=[("expanded", []), ("expanded", []), ("full", [])])
            with patch.object(advanced, "_device_name", return_value="HUAWEI Mate XT | ULTIMATE DESIGN"), \
                 patch.object(advanced, "_device_model", return_value="GRL-AL10"), \
                 patch.object(advanced, "dms_dump", return_value=self.DMS_M_G_WINDOW), \
                 patch.object(advanced, "hdc_shell", return_value="ok") as shell:
                self.assertTrue(ops.set_fold_state("full", timeout=3))
            sent = [c.args[1] for c in shell.call_args_list if c.args and len(c.args) > 1]
            self.assertTrue(any("-g" in a for a in sent))
            self.assertIn("fb3-sn", advanced._FALLBACK_NOTICE_SHOWN)

    def test_c4_dual_fold_safety_without_registry(self):
        # C4：双折安全钉（无 registry 路径）——展开态 Bounds==PhyBounds 不读 full
        for name, model in [("HUAWEI Mate X5", "ALT-AL10"), ("HUAWEI Pura X", "SFS-AL00")]:
            with self.subTest(name=name), \
                 patch.object(advanced, "hdc_shell", return_value=""), \
                 patch.object(advanced, "dms_dump", return_value=self.DMS_X5_EXPANDED), \
                 patch.object(advanced, "_device_name", return_value=name), \
                 patch.object(advanced, "_device_model", return_value=model):
                self.assertEqual(advanced.query_device_form(f"fb4-{model}-sn")["fold_state"], "expanded")

    def test_c5_registry_field_wins_over_builtin(self):
        # C5：字段在场（含显式空数组）→ 只用 registry——[] 为人工关断，自定义词表覆盖内置
        with tempfile.TemporaryDirectory() as tmp:
            empty = Path(tmp) / "empty.json"
            empty.write_text(json.dumps({"trifold_keywords": []}))
            with patch.object(advanced, "_device_name") as name_probe:
                self.assertFalse(advanced._is_trifold("fb5-ks-sn", registry_path=empty))
            name_probe.assert_not_called()  # 关断即零身份探测
            self.assertNotIn("fb5-ks-sn", advanced._FALLBACK_NOTICE_SHOWN)  # 也不打回退提示
            custom = Path(tmp) / "custom.json"
            custom.write_text(json.dumps({"trifold_keywords": ["custom-fold"]}))
            with patch.object(advanced, "_device_name", return_value="HUAWEI Mate XT | ULTIMATE DESIGN"), \
                 patch.object(advanced, "_device_model", return_value="GRL-AL10"):
                self.assertFalse(advanced._is_trifold("fb5-ov-sn", registry_path=custom))  # 内置词不再生效
            self.assertNotIn("fb5-ov-sn", advanced._FALLBACK_NOTICE_SHOWN)
            with patch.object(advanced, "_device_name", return_value="Foo Custom-Fold"), \
                 patch.object(advanced, "_device_model", return_value="X1"):
                self.assertTrue(advanced._is_trifold("fb5-cu-sn", registry_path=custom))  # 自定义词命中

    def test_c6_non_trifold_without_registry_refused_zero_hidumper(self):
        # C6：无 registry + 双折身份 → FOLD_FULL_UNSUPPORTED 拒绝，零 hidumper 开合命令
        with tempfile.TemporaryDirectory() as tmp:
            driver = Mock()
            driver.get_display_size.return_value = (1000, 2000)
            ops = runtime.HypiumOperations(driver, tmp, device_sn="fb6-sn")
            ops.wake_device = Mock()
            ops.fold_state = Mock(return_value=("expanded", []))
            with patch.object(advanced, "_device_name", return_value="HUAWEI Mate X5"), \
                 patch.object(advanced, "_device_model", return_value="ALT-AL10"), \
                 patch.object(advanced, "dms_dump", return_value=self.DMS_X5_EXPANDED), \
                 patch.object(advanced, "hdc_shell") as shell:
                self.assertFalse(ops.set_fold_state("full"))
            hidumper_calls = [c for c in shell.call_args_list
                              if c.args and len(c.args) > 1 and 'hidumper' in c.args[1]]
            self.assertEqual(hidumper_calls, [])  # 允许 param get 身份探测，零开合命令

    def test_r3a_missing_registry_file_falls_back(self):
        # R3a：「不可读」分支一——文件缺失 → 回退内置
        with patch.object(advanced, "_device_name", return_value="HUAWEI Mate XT | ULTIMATE DESIGN"), \
             patch.object(advanced, "_device_model", return_value="GRL-AL10"):
            self.assertTrue(advanced._is_trifold("fb7a-sn", registry_path=str(Path(tempfile.mkdtemp()) / "nope.json")))

    def test_r3b_malformed_registry_json_falls_back(self):
        # R3b：「不可读」分支二——JSON 损坏 → 回退内置
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text("{broken")
            with patch.object(advanced, "_device_name", return_value="HUAWEI Mate XT | ULTIMATE DESIGN"), \
                 patch.object(advanced, "_device_model", return_value="GRL-AL10"):
                self.assertTrue(advanced._is_trifold("fb7b-sn", registry_path=str(bad)))


class EmulatorDisplayStateTests(unittest.TestCase):
    """v2.4.0 设备模拟器活体显示尺寸分类（emulator_display_states）。
    核心语义：per_device 注册状态表在场即启用——模拟器 PhysicalFoldStatus 恒 EXPAND 系
    不跟随、DMS 当前块/RS 为开机锚定值，均不可作确认通道；活体读回只有 DMS 事件最新
    一条（无事件回退当前块 Bounds）；尺寸不落任何注册状态返回 None 不猜测。
    事件流实录锚定 2026-11-11（Mate X6 127.0.0.1:5557 / Pura X Max 5555）。"""

    X6_DMS_EXPANDED = """[11-11 17:06:38.578]: screenId: 0 rotation: 0 width: 1080 height: 2440 type: UNSPECIFIED
[11-11 17:06:44.207]: screenId: 0 rotation: 0 width: 2240 height: 2440 type: UNSPECIFIED
PhysicalFoldStatus:           EXPAND
DisplayOrientation: 0
Bounds<L,T,W,H>: 0, 0, 2440, 2240,
Density:                      3.125
"""
    X6_DMS_FOLDED = """[11-11 17:06:44.207]: screenId: 0 rotation: 0 width: 1080 height: 2440 type: UNSPECIFIED
PhysicalFoldStatus:           EXPAND
DisplayOrientation: 0
Bounds<L,T,W,H>: 0, 0, 2440, 2240,
Density:                      3.125
"""

    def write_registry(self, tmp, sn, states):
        reg = {"fold_control": {"service_id": "4607",
                                "per_device": {sn: {"emulator_display_states": states}}}}
        path = Path(tmp) / "registry.json"
        path.write_text(json.dumps(reg), encoding="utf-8")
        return str(path)

    def test_registered_states_classify_from_latest_event(self):
        # 事件流尾部 2240×2440（展开竖屏）→ expanded；RS 通道整段跳过（面板常量不可作确认）
        with tempfile.TemporaryDirectory() as tmp:
            path = self.write_registry(tmp, "emu-x6", {"folded": [1080, 2440], "expanded": [2240, 2440]})
            with patch.object(advanced, "dms_dump", return_value=self.X6_DMS_EXPANDED), \
                 patch.object(advanced, "hdc_shell") as shell:
                form = advanced.query_device_form("emu-x6", registry_path=path)
            self.assertEqual(form["fold_state"], "expanded")
            self.assertEqual(form["display_size"], (2240, 2440))
            self.assertTrue(form["emulator"])
            shell.assert_not_called()

    def test_latest_event_wins_over_stale_current_block(self):
        # 模拟器病灶复现：当前块 Bounds 恒开机值 2440×2240（谎报 expanded），
        # 事件最新一条 1080×2440 才是活体——分类必须取事件
        with tempfile.TemporaryDirectory() as tmp:
            path = self.write_registry(tmp, "emu-x6", {"folded": [1080, 2440], "expanded": [2240, 2440]})
            with patch.object(advanced, "dms_dump", return_value=self.X6_DMS_FOLDED):
                form = advanced.query_device_form("emu-x6", registry_path=path)
            self.assertEqual(form["fold_state"], "folded")
            self.assertEqual(form["display_size"], (1080, 2440))

    def test_axis_order_free_landscape_match(self):
        # 宽折展开横屏实录：事件 2584×1828（W>H）无序对命中登记 [1828, 2584]
        with tempfile.TemporaryDirectory() as tmp:
            path = self.write_registry(tmp, "emu-wide", {"folded": [1264, 1848], "expanded": [1828, 2584]})
            dms = ("[11-11 17:00:45.862]: screenId: 0 rotation: 270 width: 2584 height: 1828 type: UNSPECIFIED\n"
                   "PhysicalFoldStatus:           EXPAND\n")
            with patch.object(advanced, "dms_dump", return_value=dms):
                self.assertEqual(advanced.query_device_form("emu-wide", registry_path=path)["fold_state"], "expanded")

    def test_no_events_falls_back_to_current_bounds(self):
        # 开机后零事件：当前块 Bounds 即真实值（boot 态），回退可用
        with tempfile.TemporaryDirectory() as tmp:
            path = self.write_registry(tmp, "emu-x6", {"folded": [1080, 2440], "expanded": [2240, 2440]})
            dms = "PhysicalFoldStatus:           EXPAND\nBounds<L,T,W,H>: 0, 0, 2240, 2440,\n"
            with patch.object(advanced, "dms_dump", return_value=dms):
                form = advanced.query_device_form("emu-x6", registry_path=path)
            self.assertEqual(form["fold_state"], "expanded")
            self.assertEqual(form["display_size"], (2240, 2440))

    def test_unregistered_size_returns_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.write_registry(tmp, "emu-x6", {"folded": [1080, 2440], "expanded": [2240, 2440]})
            dms = ("[11-11 17:06:44.207]: screenId: 0 rotation: 0 width: 1234 height: 5678 type: UNSPECIFIED\n"
                   "PhysicalFoldStatus:           EXPAND\n")
            with patch.object(advanced, "dms_dump", return_value=dms):
                self.assertIsNone(advanced.query_device_form("emu-x6", registry_path=path)["fold_state"])

    def test_missing_registry_or_field_keeps_real_device_path(self):
        # registry 缺席/字段缺席 → 不启用 override，真机 DMS-first 链路原样
        self.assertEqual(advanced.load_emulator_display_states("plain-sn", registry_path=None), {})
        with patch.object(advanced, "hdc_shell", return_value=""), \
             patch.object(advanced, "dms_dump", return_value="PhysicalFoldStatus: FOLDED"):
            self.assertEqual(advanced.query_device_form("plain-sn")["fold_state"], "folded")

    def test_set_fold_state_emulator_sends_per_device_arg_and_confirms(self):
        # 整链切换：per_device args（folded→-m）+ 轮询确认（活体分类命中 accept）
        with tempfile.TemporaryDirectory() as tmp:
            path = self.write_registry(tmp, "emu-x6", {"folded": [1080, 2440], "expanded": [2240, 2440]})
            reg = json.loads(Path(path).read_text(encoding="utf-8"))
            reg["fold_control"]["per_device"]["emu-x6"]["args"] = {"folded": "-m", "expanded": "-f"}
            Path(path).write_text(json.dumps(reg), encoding="utf-8")
            driver = Mock()
            ops = runtime.HypiumOperations(driver, tmp, device_sn="emu-x6", device_registry_path=path)
            ops.wake_device = Mock()
            ops.wait = Mock()
            ops.fold_state = Mock(side_effect=[("expanded", []), ("folded", [])])
            with patch.object(advanced, "hdc_shell", return_value="ok") as shell:
                self.assertTrue(ops.set_fold_state("folded", timeout=3))
            sent = [c.args[1] for c in shell.call_args_list if c.args and len(c.args) > 1]
            self.assertTrue(any("-m" in a for a in sent))


if __name__=="__main__":unittest.main()
