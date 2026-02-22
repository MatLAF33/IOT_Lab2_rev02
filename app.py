from fastapi import FastAPI, HTTPException, Response, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, validator
from uuid import UUID, uuid4
from datetime import datetime

app = FastAPI()

# 2 mainenance db rules
class MaintenanceRecord(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    equipment_name: str
    description: str
    priority: str
    status: str
    technician: str
    department: str

#9 Bonus: validations
# priority only accepts "low", "medium", "high", "critical" on both models (+5), status only accepts "pending", 
# "in_progress", "completed" on both models (+5), Invalid values return 422 automatically (+5)..

#it's deprecated but it works new version of pydantic use @field_validator 
#status code is 422
    @validator("priority")
    def validate_priority(cls, value):
        allowed_priorities = {"low", "medium", "high", "critical"}
        if value not in allowed_priorities:
            raise ValueError(f"Priority must be one of {allowed_priorities}")
        return value    
    
    @validator("status")
    def validate_status(cls, value):
        allowed_status={"pending", "in_progress", "completed"}
        if value not in allowed_status:
            raise ValueError(f"Status must be one of {allowed_status}") 
        return value
        



#update model
class MaintenanceRecordUpdate(BaseModel):
    equiptment_name: str | None = None
    description: str | None = None
    priority: str | None = None
    status: str | None = None
    technician: str | None = None
    department: str | None = None

# 3 dict[] construtor is used to create a dictionary with keys of type UUID and values of type MaintenanceRecord
Maintanance_db: dict[UUID, MaintenanceRecord] = {}

#4 post endpoint
@app.post("/maintenance")
def create_maintenance_record(record: MaintenanceRecord):
    Maintanance_db[record.id] = record
    return JSONResponse(content=record.model_dump(mode="json"), status_code=status.HTTP_201_CREATED)


#5. GET Endpoints
 #5a get all records
@app.get("/maintenance/all")
def get_all_records():
    if len(Maintanance_db) == 0:
         return Response(status_code=204)
    else:
        return Maintanance_db
                                 
#5b get record by id
@app.get("/maintenance/find/{record_id}")
def get_record_by_id(record_id: UUID):
    record = Maintanance_db.get(record_id)
    if record is None:
        raise HTTPException(detail=f"Maintenance record with id: {str(record_id)} not found", status_code=404)
    return record    

#6. PUT Endpoint: create new record if id does not exist or overwrite existing record if id exists
@app.put("/maintenance/change/{record_id}")
def update_maintenance_record(record_id:UUID, updated_record: MaintenanceRecord):
    #check existing record from database 
    exists= record_id in Maintanance_db

    #create new record if it does not exist
    if not exists:
        updated_record.created_at = datetime.now()
        Maintanance_db[record_id] = updated_record
        return JSONResponse(content=updated_record.model_dump(mode="json"), status_code=status.HTTP_201_CREATED)
    
    #update existing record
    else:
        existing_record = Maintanance_db[record_id]
        updated_record.created_at = existing_record.created_at
        updated_record.updated_at = datetime.now()
        Maintanance_db[record_id] = updated_record
        return JSONResponse(content=updated_record.model_dump(mode="json"), status_code=status.HTTP_200_OK)
    
#7. PATCH Endpoint: makes partial edits to exisitng records
@app.patch("/maintenance/edit/{record_id}")
def partial_update_maintenance_record(record_id: UUID, record_update: MaintenanceRecordUpdate):
    exists= record_id in Maintanance_db
    if not exists:
        raise HTTPException(detail=f"Maintenance record with id: {str(record_id)} not found", status_code=404)
    
    existing_record = Maintanance_db[record_id]

    update_data = record_update.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(existing_record, field, value)

    existing_record.updated_at = datetime.now()
    Maintanance_db[record_id] = existing_record

    return JSONResponse(content=existing_record.model_dump(mode="json"), status_code=status.HTTP_200_OK)
    
#8. DELETE Endpoint: delete record by id
@app.delete("/maintenance/delete/{record_id}")
def delete_maintenance_record(record_id: UUID):
    exists = record_id in Maintanance_db

    if not exists:
        raise HTTPException(detail=f"Maintenance record with id: {str(record_id)} not found", status_code=404)

    del Maintanance_db[record_id]
    return Response(status_code=204)





#Swagger UI at http://127.0.0.1:8000/docs 




