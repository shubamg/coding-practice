import unittest

from doordash.doordash_order_deliveries import DoublyLinkedList, Node


class TestDoublyLinkedList(unittest.TestCase):

    def setUp(self):
        """Create a fresh doubly linked list before each test."""
        self.dll = DoublyLinkedList()

    def test_empty_list(self):
        """Test behavior when the list is empty."""
        self.assertIsNone(self.dll.get_head(), "Head should be None in an empty list")
        self.assertIsNone(self.dll.get_tail(), "Tail should be None in an empty list")
        self.assertEqual(str(self.dll), "[]", "Empty list should have representation []")

    def test_insert_single_node(self):
        """Test inserting a single node into an empty list."""
        node = Node(10)
        self.dll.insert(None, node)  # Insert when list is empty
        self.assertEqual(self.dll.get_head(), node, "Head should be the inserted node")
        self.assertEqual(self.dll.get_tail(), node, "Tail should be the same as head for single-node list")
        self.assertEqual(str(self.dll), "[10]", "List representation should match")

    def test_insert_multiple_nodes(self):
        """Test inserting multiple nodes at different positions."""
        n1, n2, n3 = Node(1), Node(2), Node(3)

        # Insert first node
        self.dll.insert(None, n1)
        self.assertEqual(self.dll.get_head(), n1)
        self.assertEqual(self.dll.get_tail(), n1)

        # Insert after first node
        self.dll.insert(n1, n2)
        self.assertEqual(self.dll.get_tail(), n2)
        self.assertEqual(str(self.dll), "[1, 2]")

        # Insert after second node
        self.dll.insert(n2, n3)
        self.assertEqual(self.dll.get_tail(), n3)
        self.assertEqual(str(self.dll), "[1, 2, 3]")

    def test_delete_middle_node(self):
        """Test deleting a node in the middle of the list."""
        n1, n2, n3 = Node(1), Node(2), Node(3)
        self.dll.insert(None, n1)
        self.dll.insert(n1, n2)
        self.dll.insert(n2, n3)

        self.dll.delete(n2)  # Delete middle node
        self.assertEqual(str(self.dll), "[1, 3]", "Middle node should be removed")

    def test_delete_head(self):
        """Test deleting the head node."""
        n1, n2 = Node(1), Node(2)
        self.dll.insert(None, n1)
        self.dll.insert(n1, n2)

        self.dll.delete(n1)  # Delete head
        self.assertEqual(self.dll.get_head(), n2, "New head should be n2 after deleting n1")
        self.assertEqual(str(self.dll), "[2]")

    def test_delete_tail(self):
        """Test deleting the tail node."""
        n1, n2 = Node(1), Node(2)
        self.dll.insert(None, n1)
        self.dll.insert(n1, n2)

        self.dll.delete(n2)  # Delete tail
        self.assertEqual(self.dll.get_tail(), n1, "New tail should be n1 after deleting n2")
        self.assertEqual(str(self.dll), "[1]")

    def test_delete_last_node(self):
        """Test deleting the last remaining node in the list."""
        n1 = Node(1)
        self.dll.insert(None, n1)
        self.dll.delete(n1)

        self.assertIsNone(self.dll.get_head(), "List should be empty after deleting last node")
        self.assertIsNone(self.dll.get_tail(), "Tail should also be None after deletion")
        self.assertEqual(str(self.dll), "[]")

    def test_repr(self):
        """Test string representation of the list."""
        n1, n2, n3 = Node(1), Node(2), Node(3)
        self.dll.insert(None, n1)
        self.dll.insert(n1, n2)
        self.dll.insert(n2, n3)

        self.assertEqual(str(self.dll), "[1, 2, 3]", "__repr__ should return correct string")


if __name__ == "__main__":
    unittest.main()
