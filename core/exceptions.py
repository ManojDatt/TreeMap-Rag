"""Custom exceptions for TreeMapRag"""


class TreeMapRagException(Exception):
    """Base exception for TreeMapRag"""
    pass


class DocumentProcessingException(TreeMapRagException):
    """Exception during document processing"""
    pass


class TreeGenerationException(TreeMapRagException):
    """Exception during tree generation"""
    pass


class RetrievalException(TreeMapRagException):
    """Exception during retrieval"""
    pass


class LLMException(TreeMapRagException):
    """Exception from LLM services"""
    pass
