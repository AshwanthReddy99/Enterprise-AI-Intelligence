
from fastapi import (
    APIRouter,
    HTTPException
)

from app.schemas.evaluation import (
    SingleEvaluationRequest,
    BatchEvaluationRequest
)

from app.services.evaluation_dataset import (
    get_evaluation_dataset,
    get_evaluation_case
)

from app.services.evaluation_service import (
    evaluate_single_case,
    run_evaluation
)


router = APIRouter()


@router.get("/dataset")
def evaluation_dataset_api():

    dataset = get_evaluation_dataset()

    return {
        "total_cases": len(dataset),
        "dataset": dataset
    }


@router.get("/dataset/{case_id}")
def evaluation_case_api(case_id: str):

    case = get_evaluation_case(case_id)

    if case is None:

        raise HTTPException(
            status_code=404,
            detail="Evaluation case not found"
        )

    return case


@router.post("/single")
def single_evaluation_api(
    request: SingleEvaluationRequest
):

    try:

        return evaluate_single_case(
            **request.model_dump()
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.post("/run")
def batch_evaluation_api(
    request: BatchEvaluationRequest
):

    try:

        return run_evaluation(
            **request.model_dump()
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
