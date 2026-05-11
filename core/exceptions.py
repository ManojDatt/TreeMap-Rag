"""Custom exceptions for PageIndex AI"""


class PageIndexException(Exception):
    """Base exception for PageIndex"""
    pass


class DocumentProcessingException(PageIndexException):
    """Exception during document processing"""
    pass


class TreeGenerationException(PageIndexException):
    """Exception during tree generation"""
    pass


class RetrievalException(PageIndexException):
    """Exception during retrieval"""
    pass


class LLMException(PageIndexException):
    """Exception from LLM services"""
    pass
