
def check_word_limit(draft: str, word_limit: int) -> dict:
    """
    Check whether a report exceeds its word limit.

    Args:
        draft: The report text.
        word_limit: The maximum number of allowed words.

    Returns:
        A dictionary containing the checking results.
    """

    # 1. Validate the input
    if not isinstance(draft, str):
        raise ValueError("Draft must be a string.")

    if type(word_limit) is not int or word_limit <= 0:
        raise ValueError("Word limit must be a positive integer.")

    # 2. Count the words
    word_count = len(draft.split())

    # 3. Calculate the difference
    remaining = word_limit - word_count

    # 4. Return the result
    return {
        "word_count": word_count,
        "word_limit": word_limit,
        "status": "within_limit" if remaining >= 0 else "over_limit",
        "remaining_words": max(remaining, 0),
        "exceeded_by": max(-remaining, 0)
    }


def normalise_text(text: str) -> str:
    """Make text comparison insensitive to case and extra spaces."""
    return " ".join(text.casefold().split())


def validate_evidence(brief: str, extracted_items: list) -> dict:
    """
    Check whether extracted evidence appears in the original assignment brief.
    """

    # 1. Validate inputs
    if not isinstance(brief, str) or not brief.strip():
        raise ValueError("The original brief cannot be empty.")

    if not isinstance(extracted_items, list):
        raise ValueError("Extracted items must be a list.")

    results = []

    # 2. Prepare the original text
    normalised_brief = normalise_text(brief)

    # 3. Check each extracted item
    for item in extracted_items:

        if not isinstance(item, dict):
            raise ValueError("Each item must be a dictionary.")

        label = str(item.get("label", "")).strip()
        evidence = str(item.get("evidence", "")).strip()

        if not label:
            raise ValueError("Every item must have a label.")

        if not evidence:
            status = "no_evidence"

        elif normalise_text(evidence) in normalised_brief:
            status = "verified"

        else:
            status = "not_found"

        results.append({
            "label": label,
            "evidence": evidence,
            "status": status
        })

    # 4. Count verified items
    verified_count = sum(
        item["status"] == "verified"
        for item in results
    )

    # 5. Return structured results
    return {
        "total_items": len(results),
        "verified_count": verified_count,
        "items": results
    }

def check_submission_readiness(
    requirements: list,
    completed_ids: list
) -> dict:
    """
    Check which assignment requirements have been completed.

    Args:
        requirements: A list of assignment requirements.
        completed_ids: IDs of requirements marked as completed.

    Returns:
        A dictionary containing completion information.
    """

    # 1. Validate the input
    if not isinstance(requirements, list) or not requirements:
        raise ValueError("At least one requirement must be provided.")

    if not isinstance(completed_ids, list):
        raise ValueError("Completed IDs must be a list.")

    requirement_ids = []

    # 2. Check each requirement
    for item in requirements:

        if not isinstance(item, dict):
            raise ValueError("Each requirement must be a dictionary.")

        item_id = item.get("id")
        description = item.get("description")

        if not isinstance(item_id, str) or not item_id.strip():
            raise ValueError("Every requirement needs a valid ID.")

        if not isinstance(description, str) or not description.strip():
            raise ValueError("Every requirement needs a description.")

        item_id = item_id.strip()

        if item_id in requirement_ids:
            raise ValueError("Requirement IDs must be unique.")

        requirement_ids.append(item_id)

    # 3. Validate completed IDs
    completed = set()

    for item_id in completed_ids:

        if not isinstance(item_id, str) or not item_id.strip():
            raise ValueError("Completed IDs must be valid strings.")

        completed.add(item_id.strip())

    # 4. Identify pending requirements
    known_ids = set(requirement_ids)

    pending = [
        item for item in requirements
        if item["id"].strip() not in completed
    ]

    # 5. Identify unknown completed IDs
    unknown_completed = sorted(completed - known_ids)

    # 6. Calculate completion statistics
    completed_count = len(requirements) - len(pending)

    # 7. Return structured results
    return {
        "total_requirements": len(requirements),
        "completed_count": completed_count,
        "pending_items": pending,
        "unknown_completed_ids": unknown_completed,
        "ready": len(pending) == 0 and len(unknown_completed) == 0
    }




def check_citation_consistency(
    in_text_citations: list,
    reference_entries: list
) -> dict:
    """
    Compare in-text citations with reference list entries.

    Both inputs should contain dictionaries with:
    first_author and year.

    The first author's surname and publication year
    are used as the matching key.
    """

    # 1. Validate input types
    if not isinstance(in_text_citations, list):
        raise ValueError("In-text citations must be a list.")

    if not isinstance(reference_entries, list):
        raise ValueError("Reference entries must be a list.")

    # 2. Create a normalised citation key
    def make_key(item):
        if not isinstance(item, dict):
            raise ValueError("Each entry must be a dictionary.")

        author = item.get("first_author")
        year = item.get("year")

        if not isinstance(author, str) or not author.strip():
            raise ValueError("A valid first author is required.")

        if isinstance(year, bool) or not isinstance(year, (str, int)):
            raise ValueError("A valid publication year is required.")

        year = str(year).strip()

        if not year:
            raise ValueError("Publication year cannot be empty.")

        author = author.strip().casefold().rstrip(".,")
        year = year.casefold()

        return (author, year)

    # 3. Process in-text citations
    citation_keys = {}

    for item in in_text_citations:
        key = make_key(item)
        citation_keys[key] = key

    # 4. Process reference entries
    reference_keys = {}
    duplicate_references = []

    for index, item in enumerate(reference_entries, start=1):
        key = make_key(item)

        if key in reference_keys:
            duplicate_references.append({
                "first_author": key[0],
                "year": key[1],
                "duplicate_entry": index
            })
        else:
            reference_keys[key] = index

    # 5. Find citations without matching references
    missing_references = [
        {
            "first_author": author,
            "year": year
        }
        for author, year in sorted(
            set(citation_keys) - set(reference_keys)
        )
    ]

    # 6. Find references not cited in the text
    uncited_references = [
        {
            "first_author": author,
            "year": year
        }
        for author, year in sorted(
            set(reference_keys) - set(citation_keys)
        )
    ]

    # 7. Calculate matching results
    matched = set(citation_keys) & set(reference_keys)

    return {
        "unique_in_text_citations": len(citation_keys),
        "unique_reference_entries": len(reference_keys),
        "matched_count": len(matched),
        "citations_missing_from_reference_list": missing_references,
        "references_not_cited_in_text": uncited_references,
        "duplicate_reference_entries": duplicate_references,
        "all_citations_matched": len(missing_references) == 0,
        "all_references_cited": len(uncited_references) == 0
    }
