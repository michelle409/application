from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from database import Base  # Base class your database.py already defines

class Workspace(Base):
    __tablename__ = "workspaces"

    id = Column(Integer, primary_key=True, index=True)  # unique identifier for this workspace
    name = Column(String, nullable=False)  # display name, e.g. "Acme Retail"
    email_domain = Column(String, nullable=False, unique=True)  # must be unique, used to resolve which workspace a login belongs to
    created_at = Column(DateTime(timezone=True), server_default=func.now())  # audit trail


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)  # unique identifier for this user
    workspace_id = Column(Integer, ForeignKey("workspaces.id"), nullable=False)  # which company this user belongs to, used for multi-tenant isolation
    full_name = Column(String, nullable=False)
    email = Column(String, nullable=False)  # unique only within a workspace, not globally
    password_hash = Column(String, nullable=False)  # bcrypt hash, never store plain password
    role = Column(String, nullable=False)  # admin / coordinator / member / viewer
    status = Column(String, nullable=False, default="pending")  # pending / active / temp_password_expired / disabled
    must_set_password = Column(Boolean, nullable=False, default=True)  # true until user sets their own password
    temp_password_expires_at = Column(DateTime(timezone=True), nullable=True)  # only set when a temp password is issued
    last_login_at = Column(DateTime(timezone=True), nullable=True)  # updated every successful login
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(Integer, primary_key=True, index=True)
    workspace_id = Column(Integer, ForeignKey("workspaces.id"), nullable=False)  # scopes this log entry to one company
    actor_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)  # admin who performed the action
    target_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)  # user the action was performed on
    action = Column(String, nullable=False)  # e.g. disable_user, enable_user, reset_password
    reason = Column(String, nullable=True)  # only required for disable_user
    created_at = Column(DateTime(timezone=True), server_default=func.now())