from pydantic import BaseModel, Field


class Account(BaseModel):
    email: str
    color: str
    msgs: int
    last: str
    owner: str


class Application(BaseModel):
    id: int | None = None
    user_id: str
    company: str
    role: str
    status: str
    applied: str
    updated: str
    account: str
    from_email: str = Field(alias="from")
    subject: str
    snippet: str
    kind: str
    confidence: str
    notes: str

    class Config:
        populate_by_name = True


class FeedItem(BaseModel):
    id: str
    appId: int
    subject: str
    kind: str
    when: str
    acct: str
    conf: str
    state: str
