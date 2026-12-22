"""Focused regression tests for the BST implementation embedded in tree.ipynb."""

import json
import unittest
from pathlib import Path


def _load_tree_functions():
    notebook_path = Path(__file__).resolve().parents[1] / "tree.ipynb"
    notebook = json.loads(notebook_path.read_text(encoding="utf-8"))
    required_definitions = (
        "class treeNode:",
        "def insert(",
        "def inorder_traversal(",
        "def search(",
        "def delete_node(",
    )
    candidates = []

    for cell in notebook.get("cells", []):
        if cell.get("cell_type") != "code":
            continue
        source = cell.get("source", [])
        source_text = "".join(source) if isinstance(source, list) else source
        if all(definition in source_text for definition in required_definitions):
            candidates.append(source_text)

    if len(candidates) != 1:
        raise AssertionError(
            "Expected exactly one notebook code cell containing the BST definitions"
        )

    namespace = {"__name__": "tree_notebook_under_test"}
    exec(compile(candidates[0], str(notebook_path), "exec"), namespace)
    return namespace


class TestTreeNotebookAlgorithms(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        functions = _load_tree_functions()
        cls.insert = staticmethod(functions["insert"])
        cls.inorder_traversal = staticmethod(functions["inorder_traversal"])
        cls.search = staticmethod(functions["search"])
        cls.delete_node = staticmethod(functions["delete_node"])

    def build_tree(self, values):
        root = None
        for value in values:
            root = self.insert(root, value)
        return root

    def test_insert_preserves_inorder_ordering(self):
        root = self.build_tree([5, 3, 7, 2, 4, 6, 8])

        self.assertEqual(self.inorder_traversal(root), [2, 3, 4, 5, 6, 7, 8])

    def test_search_returns_matching_node_and_none_for_missing_value(self):
        root = self.build_tree([5, 3, 7, 2, 4, 6, 8])

        self.assertEqual(self.search(root, 4).value, 4)
        self.assertIsNone(self.search(root, 99))

    def test_delete_leaf_node(self):
        root = self.build_tree([5, 3, 7, 2, 4, 6, 8])
        root = self.delete_node(root, 2)

        self.assertEqual(self.inorder_traversal(root), [3, 4, 5, 6, 7, 8])

    def test_delete_node_with_one_child(self):
        left_child_tree = self.build_tree([5, 3, 2, 7])
        left_child_tree = self.delete_node(left_child_tree, 3)
        right_child_tree = self.build_tree([5, 3, 7, 8])
        right_child_tree = self.delete_node(right_child_tree, 7)

        self.assertEqual(self.inorder_traversal(left_child_tree), [2, 5, 7])
        self.assertEqual(self.inorder_traversal(right_child_tree), [3, 5, 8])

    def test_delete_node_with_two_children(self):
        root = self.build_tree([5, 3, 7, 2, 4, 6, 8])
        root = self.delete_node(root, 3)

        self.assertEqual(self.inorder_traversal(root), [2, 4, 5, 6, 7, 8])

    def test_delete_root_and_empty_tree(self):
        root = self.build_tree([5, 3, 7])
        root = self.delete_node(root, 5)

        self.assertEqual(self.inorder_traversal(root), [3, 7])
        self.assertIsNone(self.delete_node(None, 5))
        self.assertIsNone(self.search(None, 5))


if __name__ == "__main__":
    unittest.main()
