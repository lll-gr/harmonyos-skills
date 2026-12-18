import copy
import unittest
from assets.hypium.issue_coverage import allocate, validate_cases


def target(tid, bp="sm", **kw):
    return dict(id=tid, breakpoint=bp, source="issues[0].verification", requirement="验证布局", **kw)


def device(sn, form, points):
    return dict(sn=sn, form=form, states=[dict(breakpoint=bp, orientation=o, basis="设备资料及现场探测") for bp,o in points])

class CoverageTests(unittest.TestCase):
    def setUp(self):
        self.phone=device("phone", "phone", [("sm","portrait")])
        self.fold=device("fold", "foldable", [("sm","portrait"),("md","portrait"),("lg","landscape")])

    def plan(self, targets, devices=None):
        return allocate([dict(issueId="I1", targets=targets)], devices or [self.phone,self.fold])

    def test_dedup_phone_and_fold_sm_and_concentrate_device(self):
        p=self.plan([target("phone-sm",sourceForms=["phone"]),target("fold-sm",sourceForms=["foldable"]),target("fold-md","md")])
        self.assertEqual(len(p["assignments"]),2)
        self.assertEqual({a["device_sn"] for a in p["assignments"]},{"fold"})
        row=p["assignments"][0]
        self.assertEqual(row["device_sn"],"fold")
        self.assertEqual(len(row["states"]),1)
        self.assertEqual(row["states"][0]["targetIds"],["phone-sm","fold-sm"])
        self.assertEqual(row["states"][0]["sourceForms"],["phone","foldable"])

    def test_exact_phone_requirement_cannot_be_replaced(self):
        p=self.plan([target("phone-sm",deviceConstraint={"form":"phone"}),target("fold-sm",deviceConstraint={"form":"foldable"})])
        self.assertEqual({a["device_sn"] for a in p["assignments"]},{"phone","fold"})
        missing=self.plan([target("phone-sm",deviceConstraint={"form":"phone"})],[self.fold])
        self.assertEqual(len(missing["unavailable"]),1)

    def test_orientation_and_transition_are_not_deduplicated(self):
        d=device("pad","tablet",[("md","portrait"),("md","landscape")])
        p=self.plan([target("p","md",orientation="portrait"),target("l","md",orientation="landscape"),target("transition","md",sequenceId="fold-unfold",sequenceOrder=0)],[d])
        self.assertEqual(len(p["assignments"]),3)

    def test_missing_breakpoint_remains_unavailable_not_substituted(self):
        p=self.plan([target("xl","xl")])
        self.assertEqual(p["assignments"],[])
        self.assertEqual(len(p["unavailable"]),1)

    def test_tie_prefers_trifold_and_uses_additional_device_for_xl(self):
        tri=device("tri","trifold",[("sm","portrait"),("md","portrait"),("lg","landscape")])
        pad=device("pad","tablet",[("xl","landscape")])
        p=self.plan([target(bp,bp) for bp in ("sm","md","lg","xl")],[self.fold,tri,pad])
        self.assertEqual([a["device_sn"] for a in p["assignments"]],["tri","tri","tri","pad"])

    def test_no_cross_issue_dedup_or_input_mutation(self):
        req=[dict(issueId="I1",targets=[target("sm")]),dict(issueId="I2",targets=[target("sm")])]
        old=copy.deepcopy(req)
        self.assertEqual(len(allocate(req,[self.fold])["assignments"]),2)
        self.assertEqual(req,old)

    def test_reject_invalid_or_unsupported_constraints(self):
        for t in [target("x","unknown"),target("x",deviceConstraint={"imagined":True}),target("x",orientation="sideways")]:
            with self.assertRaises(ValueError):self.plan([t])

    def test_case_binding_coverage_and_duplicate_guards(self):
        p=self.plan([target("sm")])
        c=dict(issueId="I1",device_sn="fold",verifyStates=[dict(id="sm",breakpoint="sm",coverageTargetIds=["sm"])])
        validate_cases(p,[c])
        for cases in [[],[c,c],[dict(c,device_sn="phone")],[dict(c,verifyStates=[dict(breakpoint="md",coverageTargetIds=["sm"])])]]:
            with self.assertRaises(ValueError):validate_cases(p,cases)

    def test_unknown_breakpoint_preserves_device_scope(self):
        t=dict(id="native",coverageMode="device",deviceConstraint={"form":"phone"},source="issue",requirement="保留设备要求")
        p=self.plan([t])
        self.assertEqual(p["assignments"][0]["device_sn"],"phone")
        self.assertNotIn("breakpoint",p["assignments"][0]["states"][0]["deviceState"])
        missing=self.plan([t],[self.fold])
        self.assertEqual(len(missing["unavailable"]),1)



    def test_comparison_keeps_order_and_single_case(self):
        p=self.plan([target("after","lg",sequenceId="unfold",sequenceOrder=1),target("before","sm",sequenceId="unfold",sequenceOrder=0)])
        self.assertEqual(len(p["assignments"]),1)
        rows=p["assignments"][0]["states"]
        self.assertEqual([r["targetIds"] for r in rows],[["before"],["after"]])
        states=[dict(id=str(i),coverageTargetIds=r["targetIds"],**r["required"]) for i,r in enumerate(rows)]
        c=dict(issueId="I1",device_sn="fold",verifyStates=states)
        validate_cases(p,[c])
        with self.assertRaises(ValueError):
            validate_cases(p,[dict(c,verifyStates=list(reversed(states)))])
        split=[dict(c,verifyStates=[state]) for state in states]
        with self.assertRaises(ValueError):validate_cases(p,split)

    def test_comparison_cannot_split_across_devices_or_ignore_missing_state(self):
        phone=device("phone","phone",[("sm","portrait")])
        tablet=device("pad","tablet",[("lg","landscape")])
        targets=[target("before","sm",sequenceId="flow",sequenceOrder=0),target("after","lg",sequenceId="flow",sequenceOrder=1)]
        p=self.plan(targets,[phone,tablet])
        self.assertEqual(p["assignments"],[])
        self.assertEqual(len(p["unavailable"]),2)
        targets[1]["breakpoint"]="xl"
        p=self.plan(targets,[self.fold])
        self.assertEqual(p["assignments"],[])
        self.assertEqual(len(p["unavailable"]),2)
