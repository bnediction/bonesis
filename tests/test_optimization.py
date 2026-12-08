import unittest

import bonesis
import networkx as nx


class TestOptimization(unittest.TestCase):
    constant_networks = {("0", "0"), ("0", "1"), ("1", "0"), ("1", "1")}

    def setUp(self):
        graph = nx.DiGraph()
        graph.add_nodes_from(("a", "b"))
        self.bo = bonesis.BoNesis(bonesis.InfluenceGraph(graph, maxclause=1))
        self.bo.settings["quiet"] = True

    def test_optn_without_objective_enumerates_all_models(self):
        for workaround in (0, 1, 2):
            with self.subTest(clingo_gil_workaround=workaround):
                view = self.bo.boolean_networks(
                    mode="optN", clingo_gil_workaround=workaround
                )
                self._assert_constant_networks(view)

    def test_objective_removed_by_grounding_enumerates_all_models(self):
        self.bo.custom("weak_constant(N) :- node(N).")
        self.bo.maximize_strong_constants()
        self.assertTrue(self.bo.has_optimizations())
        for mode in ("auto", "optN"):
            with self.subTest(mode=mode):
                view = self.bo.boolean_networks(mode=mode)
                self.assertEqual(view.mode, "optN")
                self._assert_constant_networks(view)

    def test_optn_with_zero_optimal_cost_returns_only_optimal_models(self):
        self.bo.custom('#minimize { 1 : constant("a",1) }.')
        for strategy in ("usc", "bb,lin"):
            with self.subTest(strategy=strategy):
                models = self._rules(
                    self.bo.boolean_networks(
                        mode="optN", clingo_opt_strategy=strategy
                    )
                )
                self.assertEqual(len(models), 2)
                self.assertEqual(set(models), {("0", "0"), ("0", "1")})

    def test_optn_with_constant_objective_enumerates_tied_optima(self):
        self.bo.maximize_nodes()
        self._assert_constant_networks(self.bo.boolean_networks(mode="optN"))

    def test_node_cardinality_reduced_to_zero_returns_empty_selection(self):
        graph = nx.DiGraph()
        graph.add_node("a")
        bo = bonesis.BoNesis(
            bonesis.InfluenceGraph(graph, maxclause=1, allow_skipping_nodes=True)
        )
        bo.custom(":- node(N).")
        bo.maximize_nodes()
        self.assertEqual(list(bonesis.NodesView(bo, mode="optN", quiet=True)), [set()])

    def test_node_cardinality_does_not_load_strong_constant_encoding(self):
        self.bo.all_fixpoints({self.bo.obs({"a": 0, "b": 0})})
        self.bo.maximize_nodes()
        self.bo.aspmodel.make()
        program = str(self.bo.aspmodel)
        self.assertIn("saturate(", program)
        self.assertNotIn("weak_constant(", program)
        self.assertNotIn("strong_constant(", program)

    def test_optn_without_objective_preserves_limit(self):
        models = self._rules(self.bo.boolean_networks(mode="optN", limit=2))
        self.assertEqual(len(models), 2)
        self.assertEqual(len(set(models)), 2)
        self.assertTrue(set(models) <= self.constant_networks)

    def test_optn_without_objective_applies_filters(self):
        view = self.bo.boolean_networks(mode="optN")
        view.add_filter(lambda network: str(network["a"]) == "1")
        models = self._rules(view)
        self.assertEqual(len(models), 2)
        self.assertEqual(set(models), {("1", "0"), ("1", "1")})

    def test_unsatisfiable_empty_objective_returns_no_models(self):
        self.bo.custom("weak_constant(N) :- node(N).")
        self.bo.maximize_strong_constants()
        self.bo.custom(":-.")
        self.assertEqual(list(self.bo.boolean_networks(mode="optN")), [])

    def _assert_constant_networks(self, view):
        models = self._rules(view)
        self.assertEqual(len(models), 4)
        self.assertEqual(set(models), self.constant_networks)

    def _rules(self, view):
        return [(str(network["a"]), str(network["b"])) for network in view]
