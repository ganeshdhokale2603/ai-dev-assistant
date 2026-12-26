from graph.nodes.create_plan import extract_status


def route_after_gap_analysis(state):

    print("Checking implementation routing...")

    status = extract_status(
        state.get("implementation_status", "")
    )

    if status == "UNKNOWN":
        status = extract_status(
            state.get("gap_analysis", "")
        )

    print("Detected implementation status:", status)

    if status == "IMPLEMENTED":
        print("Skipping code generation: Already implemented")
        return "skip_code_generation"

    if status == "UNKNOWN":
        print("Skipping code generation: Additional investigation required")
        return "skip_code_generation"

    if status in ("PARTIALLY_IMPLEMENTED", "NOT_IMPLEMENTED"):
        print("Proceeding with code generation")
        return "generate_code"

    return "skip_code_generation"