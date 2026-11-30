

TOOLS = [
    # Tool 1: Word Counter
    {
        "type": "function",
        "function": {
            "name": "check_word_limit",
            "description": (
                "Count the words in a report and check "
                "whether it exceeds the specified word limit."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "draft": {
                        "type": "string",
                        "description": "The full report text."
                    },
                    "word_limit": {
                        "type": "integer",
                        "description": "The maximum allowed word count."
                    }
                },
                "required": ["draft", "word_limit"],
                "additionalProperties": False
            }
        }
    },

    # Tool 2: Evidence Validator
    {
        "type": "function",
        "function": {
            "name": "validate_evidence",
            "description": (
                "Check whether extracted evidence appears "
                "in the original assignment brief."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "brief": {
                        "type": "string",
                        "description": "The original assignment brief."
                    },
                    "extracted_items": {
                        "type": "array",
                        "description": (
                            "Extracted requirements and their evidence."
                        ),
                        "items": {
                            "type": "object",
                            "properties": {
                                "label": {
                                    "type": "string"
                                },
                                "evidence": {
                                    "type": "string"
                                }
                            },
                            "required": ["label", "evidence"],
                            "additionalProperties": False
                        }
                    }
                },
                "required": ["brief", "extracted_items"],
                "additionalProperties": False
            }
        }
    },

    # Tool 3: Checklist Checker
    {
        "type": "function",
        "function": {
            "name": "check_submission_readiness",
            "description": (
                "Check which assignment requirements are completed "
                "and identify pending requirements."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "requirements": {
                        "type": "array",
                        "description": (
                            "The complete assignment checklist."
                        ),
                        "items": {
                            "type": "object",
                            "properties": {
                                "id": {
                                    "type": "string"
                                },
                                "description": {
                                    "type": "string"
                                }
                            },
                            "required": ["id", "description"],
                            "additionalProperties": False
                        }
                    },
                    "completed_ids": {
                        "type": "array",
                        "description": (
                            "IDs of completed requirements."
                        ),
                        "items": {
                            "type": "string"
                        }
                    }
                },
                "required": ["requirements", "completed_ids"],
                "additionalProperties": False
            }
        }
    },

    # Tool 4: Citation Consistency Checker
    {
        "type": "function",
        "function": {
            "name": "check_citation_consistency",
            "description": (
                "Compare in-text citations with reference list "
                "entries. Identify missing references, uncited "
                "references and duplicate reference entries."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "in_text_citations": {
                        "type": "array",
                        "description": (
                            "Citations extracted from the essay."
                        ),
                        "items": {
                            "type": "object",
                            "properties": {
                                "first_author": {
                                    "type": "string",
                                    "description": "First author's surname."
                                },
                                "year": {
                                    "type": "string",
                                    "description": "Publication year."
                                }
                            },
                            "required": ["first_author", "year"],
                            "additionalProperties": False
                        }
                    },
                    "reference_entries": {
                        "type": "array",
                        "description": (
                            "Entries extracted from the reference list."
                        ),
                        "items": {
                            "type": "object",
                            "properties": {
                                "first_author": {
                                    "type": "string",
                                    "description": "First author's surname."
                                },
                                "year": {
                                    "type": "string",
                                    "description": "Publication year."
                                }
                            },
                            "required": ["first_author", "year"],
                            "additionalProperties": False
                        }
                    }
                },
                "required": [
                    "in_text_citations",
                    "reference_entries"
                ],
                "additionalProperties": False
            }
        }
    }
]
