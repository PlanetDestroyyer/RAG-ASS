import os
import sys
import unittest
from unittest.mock import MagicMock

# Add project root to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from governance.rules import get_approved_latest_doc_ids, is_evidence_sufficient

class TestGovernance(unittest.TestCase):
    
    def test_get_approved_latest_doc_ids_non_historical(self):
        """
        Verify that DISTINCT ON is used to get approved and latest documents
        when allow_historical is False.
        """
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_conn.cursor.return_value = mock_cur
        
        # Mock fetchall to return a list of doc_ids
        mock_cur.fetchall.return_value = [("MBR-PRD-001-v2",), ("SOP-PRD-014-v2",)]
        
        doc_ids = get_approved_latest_doc_ids(mock_conn, module="Production", submodule="MBR", allow_historical=False)
        
        # Verify cursor execution
        mock_cur.execute.assert_called_once()
        query_called = mock_cur.execute.call_args[0][0]
        
        # The query should contain DISTINCT ON and order by title, submodule, effective_date DESC
        self.assertIn("DISTINCT ON", query_called)
        self.assertIn("ORDER BY", query_called)
        self.assertIn("effective_date DESC", query_called)
        self.assertIn("status = 'Approved'", query_called)
        
        # Check return value
        self.assertEqual(doc_ids, ["MBR-PRD-001-v2", "SOP-PRD-014-v2"])
        
    def test_get_approved_latest_doc_ids_historical(self):
        """
        Verify that DISTINCT ON is not used (returning historical versions)
        when allow_historical is True.
        """
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_conn.cursor.return_value = mock_cur
        mock_cur.fetchall.return_value = [("MBR-PRD-001-v1",), ("MBR-PRD-001-v2",)]
        
        doc_ids = get_approved_latest_doc_ids(mock_conn, allow_historical=True)
        
        mock_cur.execute.assert_called_once()
        query_called = mock_cur.execute.call_args[0][0]
        
        # The query should NOT contain DISTINCT ON (meaning historical versions are returned)
        self.assertNotIn("DISTINCT ON", query_called)
        self.assertIn("status = 'Approved'", query_called)
        self.assertEqual(doc_ids, ["MBR-PRD-001-v1", "MBR-PRD-001-v2"])
        
    def test_get_approved_latest_doc_ids_empty(self):
        """
        Verify that returning empty list is handled correctly when no documents exist.
        """
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_conn.cursor.return_value = mock_cur
        mock_cur.fetchall.return_value = []
        
        doc_ids = get_approved_latest_doc_ids(mock_conn)
        self.assertEqual(doc_ids, [])
        
    def test_is_evidence_sufficient_below_threshold(self):
        """
        Verify that is_evidence_sufficient returns True when the top chunk distance
        is <= the similarity threshold (0.45).
        """
        # Close match (cosine distance 0.3)
        chunks = [{"chunk_id": "c1", "distance": 0.3}]
        self.assertTrue(is_evidence_sufficient(chunks, threshold=0.45))
        
        # Exactly at threshold (cosine distance 0.45)
        chunks = [{"chunk_id": "c1", "distance": 0.45}]
        self.assertTrue(is_evidence_sufficient(chunks, threshold=0.45))
        
    def test_is_evidence_sufficient_above_threshold(self):
        """
        Verify that is_evidence_sufficient returns False when the top chunk distance
        is > the similarity threshold (0.45).
        """
        # Distant match (cosine distance 0.5)
        chunks = [{"chunk_id": "c1", "distance": 0.5}]
        self.assertFalse(is_evidence_sufficient(chunks, threshold=0.45))
        
    def test_is_evidence_sufficient_empty_chunks(self):
        """
        Verify that is_evidence_sufficient returns False when chunks are empty.
        """
        self.assertFalse(is_evidence_sufficient([], threshold=0.45))

if __name__ == "__main__":
    unittest.main()
