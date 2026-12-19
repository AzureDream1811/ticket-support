
from pydantic import BaseModel, ConfigDict


# ======== REQUEST =========
class UserUpdateRequest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    full_name: str | None = None
    email: str | None = None