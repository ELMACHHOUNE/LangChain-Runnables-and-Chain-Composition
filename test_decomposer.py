#!/usr/bin/env python3
"""
Unit test for decomposer - asserts at most 3 sub-questions returned
"""

import unittest
from unittest.mock import Mock
from parsers import parse_numbered_subquestions


class TestDecomposer(unittest.TestCase):
    
    def test_parse_numbered_subquestions_returns_at_most_3(self):
        """Test that parser returns at most 3 sub-questions"""
        # Mock message with 5 numbered lines
        mock_msg = Mock()
        mock_msg.content = "1. First question\n2. Second question\n3. Third question\n4. Fourth question\n5. Fifth question"
        
        result = parse_numbered_subquestions(mock_msg)
        self.assertLessEqual(len(result), 3, "Should return at most 3 sub-questions")
        self.assertEqual(len(result), 3, "Should return exactly 3 when more provided")
    
    def test_parse_numbered_subquestions_handles_fewer_than_3(self):
        """Test that parser handles fewer than 3 sub-questions"""
        mock_msg = Mock()
        mock_msg.content = "1. Only one question"
        
        result = parse_numbered_subquestions(mock_msg)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0], "Only one question")
    
    def test_parse_numbered_subquestions_fallback(self):
        """Test fallback when no numbered format detected"""
        mock_msg = Mock()
        mock_msg.content = "This is just a plain text response"
        
        result = parse_numbered_subquestions(mock_msg)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0], "This is just a plain text response")
    
    def test_parse_numbered_subquestions_empty(self):
        """Test empty response handling"""
        mock_msg = Mock()
        mock_msg.content = ""
        
        result = parse_numbered_subquestions(mock_msg)
        self.assertEqual(result, [])


if __name__ == "__main__":
    unittest.main()