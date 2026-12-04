
from uuid import uuid4

from app.database.connection import documents_collection


# Create a document
def create_document(document_data):

    new_document = {
        "id": str(uuid4()),
        **document_data.model_dump()
    }

    documents_collection.insert_one(new_document)

    return new_document


# Retrieve all documents
def get_all_documents():

    documents = list(
        documents_collection.find({}, {"_id": 0})
    )

    return documents


# Retrieve one document
def get_document_by_id(document_id):

    document = documents_collection.find_one(
        {"id": document_id},
        {"_id": 0}
    )

    return document


# Update a document
def update_document(document_id, document_data):

    updated_data = document_data.model_dump()

    result = documents_collection.update_one(
        {"id": document_id},
        {"$set": updated_data}
    )

    if result.matched_count == 0:
        return None

    return get_document_by_id(document_id)


# Delete a document
def delete_document(document_id):

    result = documents_collection.delete_one(
        {"id": document_id}
    )

    return result.deleted_count > 0
