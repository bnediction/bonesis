import unittest

import bonesis
import networkx as nx


class TestStrongConstants(unittest.TestCase):
    def make_problem(self):
        graph = nx.DiGraph()
        graph.add_node("a")
        bo = bonesis.BoNesis(
            bonesis.InfluenceGraph(graph, maxclause=1),
            {"zero": {"a": 0}, "one": {"a": 1}},
        )
        bo.custom('constant("a",-1).')
        return bo

    def retained_nodes(self, bo):
        bo.maximize_strong_constants()
        return next(iter(bonesis.NonStrongConstantNodesView(bo, mode="optN")))

    def test_constant_without_universal_constraints(self):
        bo = self.make_problem()
        bo.fixed(~bo.obs("zero"))
        self.assertEqual(self.retained_nodes(bo), set())

    def test_all_fixpoints_ignores_saturated_configuration(self):
        bo = self.make_problem()
        bo.fixed(~bo.obs("zero"))
        bo.all_fixpoints({bo.obs("zero")})
        self.assertEqual(self.retained_nodes(bo), set())

    def test_allreach_ignores_saturated_configuration(self):
        bo = self.make_problem()
        initial = ~bo.obs("zero")
        bo.fixed(initial)
        initial >> "fixpoints" ^ {bo.obs("zero")}
        self.assertEqual(self.retained_nodes(bo), set())

    def test_opposite_configuration_remains_weak(self):
        bo = self.make_problem()
        bo.fixed(~bo.obs("zero"))
        initial = ~bo.obs("one")
        initial >> "fixpoints" ^ {bo.obs("zero")}
        self.assertEqual(self.retained_nodes(bo), {"a"})

    def test_opposite_dynamic_configuration_remains_weak(self):
        bo = self.make_problem()
        bo.fixed(~bo.obs("zero"))
        bo.all_fixpoints({bo.obs("zero")})
        initial = bo.dyncfg(bo.obs("one"), name="initial")
        initial["a"] = 1
        self.assertEqual(self.retained_nodes(bo), {"a"})

    def test_opposite_mutant_remains_weak(self):
        bo = self.make_problem()
        bo.fixed(~bo.obs("zero"))
        bo.all_fixpoints({bo.obs("zero")})
        with bo.mutant({"a": 1}) as mutant:
            mutant.fixed(~mutant.obs("one"))
        self.assertEqual(self.retained_nodes(bo), {"a"})

    def test_universal_constraint_is_still_enforced(self):
        bo = self.make_problem()
        bo.fixed(~bo.obs("zero"))
        bo.all_fixpoints({bo.obs("one")})
        bo.maximize_strong_constants()
        self.assertEqual(bonesis.NonStrongConstantNodesView(bo).count(), 0)
