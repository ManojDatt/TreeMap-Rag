"""Audit and logging services"""

import time
from datetime import datetime
from typing import Dict, Any, List, Optional
from pageindex_ai.models.core_models import TreeNode


class AuditLogger:
    """Logs audit trails for queries"""

    def __init__(self):
        self.audit_data: Dict[str, Any] = {}

    def start_query_audit(self, query_id: str, question: str, document_id: str):
        """Start audit trail for query"""
        self.audit_data[query_id] = {
            "query_id": query_id,
            "document_id": document_id,
            "question": question,
            "timestamp": datetime.now().isoformat(),
            "stages": {},
            "total_tokens": 0,
            "response_time_ms": 0,
        }

    def log_retrieval_stage(
        self,
        query_id: str,
        selected_nodes: List[str],
        reasoning: str,
        confidence: float,
        tokens_used: int,
    ):
        """Log retrieval stage"""
        if query_id not in self.audit_data:
            return

        self.audit_data[query_id]["stages"]["retrieval"] = {
            "selected_nodes": selected_nodes,
            "reasoning": reasoning,
            "confidence": confidence,
            "tokens_used": tokens_used,
        }
        self.audit_data[query_id]["total_tokens"] += tokens_used

    def log_answer_generation_stage(
        self,
        query_id: str,
        answer: str,
        citations: List[str],
        tokens_used: int,
    ):
        """Log answer generation stage"""
        if query_id not in self.audit_data:
            return

        self.audit_data[query_id]["stages"]["answer_generation"] = {
            "answer": answer,
            "citations": citations,
            "tokens_used": tokens_used,
        }
        self.audit_data[query_id]["total_tokens"] += tokens_used

    def set_response_time(self, query_id: str, response_time_ms: float):
        """Set response time"""
        if query_id in self.audit_data:
            self.audit_data[query_id]["response_time_ms"] = response_time_ms

    def get_audit_trail(self, query_id: str) -> Optional[Dict[str, Any]]:
        """Get audit trail for query"""
        return self.audit_data.get(query_id)

    def get_explanation(self, query_id: str) -> str:
        """Get human-readable explanation"""
        audit = self.audit_data.get(query_id)
        if not audit:
            return "No audit trail found"

        lines = []
        lines.append("=" * 60)
        lines.append("QUERY AUDIT TRAIL")
        lines.append("=" * 60)
        lines.append(f"Query ID: {audit['query_id']}")
        lines.append(f"Question: {audit['question']}")
        lines.append(f"Timestamp: {audit['timestamp']}")
        lines.append("")

        # Retrieval stage
        if "retrieval" in audit["stages"]:
            retrieval = audit["stages"]["retrieval"]
            lines.append("RETRIEVAL STAGE:")
            lines.append(f"  Selected Nodes: {', '.join(retrieval['selected_nodes'])}")
            lines.append(f"  Reasoning: {retrieval['reasoning']}")
            lines.append(f"  Confidence: {retrieval['confidence']:.2%}")
            lines.append(f"  Tokens Used: {retrieval['tokens_used']}")
            lines.append("")

        # Answer generation stage
        if "answer_generation" in audit["stages"]:
            answer_gen = audit["stages"]["answer_generation"]
            lines.append("ANSWER GENERATION STAGE:")
            lines.append(f"  Tokens Used: {answer_gen['tokens_used']}")
            lines.append(f"  Citations: {len(answer_gen['citations'])}")
            lines.append("")

        # Summary
        lines.append("SUMMARY:")
        lines.append(f"  Total Tokens: {audit['total_tokens']}")
        lines.append(f"  Response Time: {audit['response_time_ms']:.0f}ms")
        lines.append("=" * 60)

        return "\n".join(lines)
