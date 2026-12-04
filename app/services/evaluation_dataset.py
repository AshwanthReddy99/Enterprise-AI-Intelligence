
EVALUATION_DATASET = [
    {
        "id": "HR-001",
        "question": "How many paid leaves do employees receive per year?",
        "department": "HR",
        "expected_answer": "24 paid leaves per year",
        "expected_evidence": [
            "24 paid leaves per year"
        ],
        "answerable": True
    },
    {
        "id": "HR-002",
        "question": "What is the employee notice period?",
        "department": "HR",
        "expected_answer": "60 days",
        "expected_evidence": [
            "60-day notice period"
        ],
        "answerable": True
    },
    {
        "id": "HR-003",
        "question": "Can employees work from home?",
        "department": "HR",
        "expected_answer": (
            "Two days per week with manager approval"
        ),
        "expected_evidence": [
            "two days per week",
            "manager approval"
        ],
        "answerable": True
    },
    {
        "id": "HR-004",
        "question": "How often are performance reviews conducted?",
        "department": "HR",
        "expected_answer": "Every six months",
        "expected_evidence": [
            "every six months"
        ],
        "answerable": True
    },
    {
        "id": "HR-005",
        "question": "How many hours must employees work daily?",
        "department": "HR",
        "expected_answer": "8 working hours per day",
        "expected_evidence": [
            "8 working hours per day"
        ],
        "answerable": True
    },
    {
        "id": "IT-001",
        "question": "How often should employees change passwords?",
        "department": "IT",
        "expected_answer": "Every 90 days",
        "expected_evidence": [
            "every 90 days"
        ],
        "answerable": True
    },
    {
        "id": "IT-002",
        "question": "How do I resolve ERR-104?",
        "department": "IT",
        "expected_answer": (
            "Request a new password reset link "
            "from the employee portal"
        ),
        "expected_evidence": [
            "request a new password reset link",
            "employee portal"
        ],
        "answerable": True
    },
    {
        "id": "IT-003",
        "question": "What should I do if my employee account is locked?",
        "department": "IT",
        "expected_answer": "Contact the IT helpdesk",
        "expected_evidence": [
            "contact the IT helpdesk"
        ],
        "answerable": True
    },
    {
        "id": "IT-004",
        "question": "How do I resolve a VPN connection failure?",
        "department": "IT",
        "expected_answer": (
            "Restart the VPN client and verify "
            "the network connection"
        ),
        "expected_evidence": [
            "restart the VPN client",
            "verify the network connection"
        ],
        "answerable": True
    },
    {
        "id": "IT-005",
        "question": "When must security incidents be reported?",
        "department": "IT",
        "expected_answer": "Within 24 hours",
        "expected_evidence": [
            "within 24 hours"
        ],
        "answerable": True
    },
    {
        "id": "UNKNOWN-001",
        "question": "What is the CEO's annual salary?",
        "department": None,
        "expected_answer": "Information unavailable",
        "expected_evidence": [],
        "answerable": False
    },
    {
        "id": "UNKNOWN-002",
        "question": "How do I resolve ERR-999?",
        "department": "IT",
        "expected_answer": "Information unavailable",
        "expected_evidence": [],
        "answerable": False
    }
]


def get_evaluation_dataset():

    return EVALUATION_DATASET


def get_evaluation_case(case_id):

    for case in EVALUATION_DATASET:

        if case["id"] == case_id:

            return case

    return None
