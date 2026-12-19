# Sinh từ alembic/schema_v1.sql bằng sqlacodegen. Đổi schema thì thêm migration rồi sửa model tương ứng.
from typing import Optional
import datetime
import decimal
import enum
import uuid

from sqlalchemy import BigInteger, Boolean, CHAR, CheckConstraint, DateTime, Enum, ForeignKeyConstraint, Index, Integer, Numeric, PrimaryKeyConstraint, SmallInteger, String, Text, UniqueConstraint, Uuid, text
from sqlalchemy.dialects.postgresql import INET, JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass


class ApiProviderEnum(str, enum.Enum):
    LLM = 'llm'
    CROSSREF = 'crossref'
    SEMANTIC_SCHOLAR = 'semantic_scholar'
    OPENALEX = 'openalex'


class BatchStatusEnum(str, enum.Enum):
    QUEUED = 'queued'
    PROCESSING = 'processing'
    COMPLETED = 'completed'
    FAILED = 'failed'


class CheckStatusEnum(str, enum.Enum):
    INITIALIZED = 'initialized'
    QUEUED = 'queued'
    EXTRACTING = 'extracting'
    VERIFYING = 'verifying'
    COMPLETED = 'completed'
    ARCHIVED = 'archived'
    FAILED = 'failed'


class CitationListTypeEnum(str, enum.Enum):
    GHOST = 'ghost'
    VERIFIED_REAL = 'verified_real'


class EmailTokenTypeEnum(str, enum.Enum):
    ACTIVATION = 'activation'
    PASSWORD_RESET = 'password_reset'


class FeedbackErrorTypeEnum(str, enum.Enum):
    WRONG_LABEL = 'wrong_label'
    WRONG_SOURCE = 'wrong_source'
    OTHER = 'other'


class FeedbackStatusEnum(str, enum.Enum):
    PENDING = 'pending'
    REVIEWING = 'reviewing'
    ACCEPTED = 'accepted'
    REJECTED = 'rejected'
    CLOSED = 'closed'


class InputTypeEnum(str, enum.Enum):
    PASTE_TEXT = 'paste_text'
    FILE_UPLOAD = 'file_upload'


class ItemTypeEnum(str, enum.Enum):
    CITATION = 'citation'
    QUOTE = 'quote'
    CLAIM = 'claim'


class KnownCitationStatusEnum(str, enum.Enum):
    CONFIRMED_GHOST = 'confirmed_ghost'
    VERIFIED_REAL = 'verified_real'
    DISPUTED = 'disputed'
    REMOVED = 'removed'


class RiskModeEnum(str, enum.Enum):
    NORMAL = 'normal'
    STRICT_ACADEMIC = 'strict_academic'


class UploadedFileKindEnum(str, enum.Enum):
    SUBMISSION = 'submission'
    SOURCE_DOCUMENT = 'source_document'


class UserRoleEnum(str, enum.Enum):
    STUDENT = 'student'
    LECTURER = 'lecturer'
    MODERATOR = 'moderator'
    ADMIN = 'admin'


class UserStatusEnum(str, enum.Enum):
    UNVERIFIED = 'unverified'
    ACTIVE = 'active'
    LOCKED_TEMPORARY = 'locked_temporary'
    LOCKED_PERMANENT = 'locked_permanent'


class VerificationLabelEnum(str, enum.Enum):
    VERIFIED = 'verified'
    UNVERIFIED = 'unverified'
    CONFLICTED = 'conflicted'


class ReasonCodes(Base):
    __tablename__ = 'reason_codes'
    __table_args__ = (
        CheckConstraint('layer = ANY (ARRAY[1, 2, 3])', name='ck_reason_codes_layer'),
        CheckConstraint('severity_rank >= 1 AND severity_rank <= 5', name='ck_reason_codes_severity'),
        PrimaryKeyConstraint('code', name='reason_codes_pkey')
    )

    code: Mapped[str] = mapped_column(String(40), primary_key=True)
    layer: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    default_label: Mapped[VerificationLabelEnum] = mapped_column(Enum(VerificationLabelEnum, values_callable=lambda cls: [member.value for member in cls], name='verification_label_enum'), nullable=False)
    severity_rank: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    title_vi: Mapped[str] = mapped_column(String(150), nullable=False)
    description_vi: Mapped[str] = mapped_column(String(500), nullable=False)
    legacy_bm2_code: Mapped[Optional[str]] = mapped_column(String(20))

    check_items: Mapped[list['CheckItems']] = relationship('CheckItems', back_populates='reason_codes')


class Users(Base):
    __tablename__ = 'users'
    __table_args__ = (
        CheckConstraint('failed_login_count >= 0 AND failed_login_count <= 20', name='ck_users_failed_login'),
        PrimaryKeyConstraint('id', name='users_pkey'),
        UniqueConstraint('email', name='users_email_key'),
        Index('idx_users_role_status', 'role', 'status')
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, server_default=text('gen_random_uuid()'))
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRoleEnum] = mapped_column(Enum(UserRoleEnum, values_callable=lambda cls: [member.value for member in cls], name='user_role_enum'), nullable=False, server_default=text("'student'::user_role_enum"))
    status: Mapped[UserStatusEnum] = mapped_column(Enum(UserStatusEnum, values_callable=lambda cls: [member.value for member in cls], name='user_status_enum'), nullable=False, server_default=text("'unverified'::user_status_enum"))
    failed_login_count: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default=text('0'))
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('now()'))
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('now()'))
    locked_until: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime(True))
    activated_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime(True))
    last_login_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime(True))

    audit_logs: Mapped[list['AuditLogs']] = relationship('AuditLogs', back_populates='actor')
    batches: Mapped[list['Batches']] = relationship('Batches', back_populates='user')
    email_tokens: Mapped[list['EmailTokens']] = relationship('EmailTokens', back_populates='user')
    known_citations_created_by: Mapped[list['KnownCitations']] = relationship('KnownCitations', foreign_keys='[KnownCitations.created_by]', back_populates='users')
    known_citations_updated_by: Mapped[list['KnownCitations']] = relationship('KnownCitations', foreign_keys='[KnownCitations.updated_by]', back_populates='users_')
    notifications: Mapped[list['Notifications']] = relationship('Notifications', back_populates='user')
    role_quotas: Mapped[list['RoleQuotas']] = relationship('RoleQuotas', back_populates='users')
    security_access_logs: Mapped[list['SecurityAccessLogs']] = relationship('SecurityAccessLogs', back_populates='user')
    user_quota_overrides_updated_by: Mapped[list['UserQuotaOverrides']] = relationship('UserQuotaOverrides', foreign_keys='[UserQuotaOverrides.updated_by]', back_populates='users')
    user_sessions: Mapped[list['UserSessions']] = relationship('UserSessions', back_populates='user')
    checks: Mapped[list['Checks']] = relationship('Checks', back_populates='user')
    uploaded_files: Mapped[list['UploadedFiles']] = relationship('UploadedFiles', back_populates='user')
    feedbacks_locked_by: Mapped[list['Feedbacks']] = relationship('Feedbacks', foreign_keys='[Feedbacks.locked_by]', back_populates='users')
    feedbacks_reviewed_by: Mapped[list['Feedbacks']] = relationship('Feedbacks', foreign_keys='[Feedbacks.reviewed_by]', back_populates='users_')
    feedbacks_user: Mapped[list['Feedbacks']] = relationship('Feedbacks', foreign_keys='[Feedbacks.user_id]', back_populates='user')


class AuditLogs(Base):
    __tablename__ = 'audit_logs'
    __table_args__ = (
        ForeignKeyConstraint(['actor_id'], ['users.id'], ondelete='SET NULL', name='audit_logs_actor_id_fkey'),
        PrimaryKeyConstraint('id', name='audit_logs_pkey'),
        Index('idx_audit_logs_actor', 'actor_id', 'created_at'),
        Index('idx_audit_logs_entity_created', 'target_entity', 'created_at')
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    action: Mapped[str] = mapped_column(String(60), nullable=False)
    target_entity: Mapped[str] = mapped_column(String(50), nullable=False)
    target_id: Mapped[str] = mapped_column(String(64), nullable=False)
    reason: Mapped[str] = mapped_column(String(500), nullable=False)
    diff_payload: Mapped[object] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('now()'))
    actor_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid)
    actor_role: Mapped[Optional[UserRoleEnum]] = mapped_column(Enum(UserRoleEnum, values_callable=lambda cls: [member.value for member in cls], name='user_role_enum'))

    actor: Mapped[Optional['Users']] = relationship('Users', back_populates='audit_logs')


class Batches(Base):
    __tablename__ = 'batches'
    __table_args__ = (
        CheckConstraint('completed_files >= 0 AND failed_files >= 0 AND (completed_files + failed_files) <= total_files', name='ck_batches_progress'),
        CheckConstraint('total_files >= 1 AND total_files <= 30', name='ck_batches_total_files'),
        ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE', name='batches_user_id_fkey'),
        PrimaryKeyConstraint('id', name='batches_pkey'),
        UniqueConstraint('batch_code', name='batches_batch_code_key'),
        Index('idx_batches_user_created', 'user_id', 'created_at')
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, server_default=text('gen_random_uuid()'))
    batch_code: Mapped[str] = mapped_column(String(30), nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    risk_mode: Mapped[RiskModeEnum] = mapped_column(Enum(RiskModeEnum, values_callable=lambda cls: [member.value for member in cls], name='risk_mode_enum'), nullable=False, server_default=text("'normal'::risk_mode_enum"))
    total_files: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    completed_files: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default=text('0'))
    failed_files: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default=text('0'))
    status: Mapped[BatchStatusEnum] = mapped_column(Enum(BatchStatusEnum, values_callable=lambda cls: [member.value for member in cls], name='batch_status_enum'), nullable=False, server_default=text("'queued'::batch_status_enum"))
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('now()'))
    completed_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime(True))

    user: Mapped['Users'] = relationship('Users', back_populates='batches')
    checks: Mapped[list['Checks']] = relationship('Checks', back_populates='batch')


class EmailTokens(Base):
    __tablename__ = 'email_tokens'
    __table_args__ = (
        CheckConstraint('expires_at > created_at', name='ck_email_tokens_expiry'),
        ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE', name='email_tokens_user_id_fkey'),
        PrimaryKeyConstraint('id', name='email_tokens_pkey'),
        UniqueConstraint('token_hash', name='email_tokens_token_hash_key'),
        Index('idx_email_tokens_user_type', 'user_id', 'token_type')
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, server_default=text('gen_random_uuid()'))
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    token_hash: Mapped[str] = mapped_column(CHAR(64), nullable=False)
    token_type: Mapped[EmailTokenTypeEnum] = mapped_column(Enum(EmailTokenTypeEnum, values_callable=lambda cls: [member.value for member in cls], name='email_token_type_enum'), nullable=False)
    expires_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('now()'))
    used_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime(True))

    user: Mapped['Users'] = relationship('Users', back_populates='email_tokens')


class KnownCitations(Base):
    __tablename__ = 'known_citations'
    __table_args__ = (
        CheckConstraint("list_type <> 'verified_real'::citation_list_type_enum OR evidence_url IS NOT NULL AND length(TRIM(BOTH FROM evidence_url)) > 0", name='ck_known_citations_verified_evidence'),
        CheckConstraint('publish_year IS NULL OR publish_year >= 1800 AND publish_year <= 2100', name='ck_known_citations_year'),
        ForeignKeyConstraint(['created_by'], ['users.id'], ondelete='SET NULL', name='known_citations_created_by_fkey'),
        ForeignKeyConstraint(['updated_by'], ['users.id'], ondelete='SET NULL', name='known_citations_updated_by_fkey'),
        PrimaryKeyConstraint('id', name='known_citations_pkey'),
        UniqueConstraint('fingerprint_hash', name='known_citations_fingerprint_hash_key'),
        Index('idx_known_citations_doi', 'doi', postgresql_where='(doi IS NOT NULL)'),
        Index('idx_known_citations_type_status', 'list_type', 'status')
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, server_default=text('gen_random_uuid()'))
    fingerprint_hash: Mapped[str] = mapped_column(CHAR(64), nullable=False)
    list_type: Mapped[CitationListTypeEnum] = mapped_column(Enum(CitationListTypeEnum, values_callable=lambda cls: [member.value for member in cls], name='citation_list_type_enum'), nullable=False)
    status: Mapped[KnownCitationStatusEnum] = mapped_column(Enum(KnownCitationStatusEnum, values_callable=lambda cls: [member.value for member in cls], name='known_citation_status_enum'), nullable=False)
    normalized_title: Mapped[str] = mapped_column(String(500), nullable=False)
    authors_text: Mapped[str] = mapped_column(String(500), nullable=False)
    raw_citation_sample: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('now()'))
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('now()'))
    publish_year: Mapped[Optional[int]] = mapped_column(SmallInteger)
    venue: Mapped[Optional[str]] = mapped_column(String(300))
    doi: Mapped[Optional[str]] = mapped_column(String(150))
    evidence_url: Mapped[Optional[str]] = mapped_column(String(1000))
    evidence_note: Mapped[Optional[str]] = mapped_column(String(500))
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid)
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid)

    users: Mapped[Optional['Users']] = relationship('Users', foreign_keys=[created_by], back_populates='known_citations_created_by')
    users_: Mapped[Optional['Users']] = relationship('Users', foreign_keys=[updated_by], back_populates='known_citations_updated_by')
    check_items: Mapped[list['CheckItems']] = relationship('CheckItems', back_populates='known_citation')


class Notifications(Base):
    __tablename__ = 'notifications'
    __table_args__ = (
        ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE', name='notifications_user_id_fkey'),
        PrimaryKeyConstraint('id', name='notifications_pkey'),
        Index('idx_notifications_user_unread', 'user_id', 'is_read', 'created_at')
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, server_default=text('gen_random_uuid()'))
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    notification_type: Mapped[str] = mapped_column(String(40), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    body: Mapped[str] = mapped_column(String(1000), nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('false'))
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('now()'))
    related_entity_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid)

    user: Mapped['Users'] = relationship('Users', back_populates='notifications')


class RoleQuotas(Base):
    __tablename__ = 'role_quotas'
    __table_args__ = (
        CheckConstraint('daily_check_limit > 0 AND max_citations_per_check > 0 AND max_citations_per_check <= 50 AND max_words_per_check > 0 AND max_words_per_check <= 10000 AND max_file_size_mb > 0 AND max_file_size_mb <= 10 AND max_batch_files >= 0 AND max_batch_files <= 30', name='ck_role_quotas_positive'),
        ForeignKeyConstraint(['updated_by'], ['users.id'], ondelete='SET NULL', name='role_quotas_updated_by_fkey'),
        PrimaryKeyConstraint('role', name='role_quotas_pkey')
    )

    role: Mapped[UserRoleEnum] = mapped_column(Enum(UserRoleEnum, values_callable=lambda cls: [member.value for member in cls], name='user_role_enum'), primary_key=True)
    daily_check_limit: Mapped[int] = mapped_column(Integer, nullable=False)
    max_citations_per_check: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text('50'))
    max_words_per_check: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text('10000'))
    max_file_size_mb: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default=text('10'))
    max_batch_files: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default=text('0'))
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('now()'))
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid)

    users: Mapped[Optional['Users']] = relationship('Users', back_populates='role_quotas')


class SecurityAccessLogs(Base):
    __tablename__ = 'security_access_logs'
    __table_args__ = (
        ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='SET NULL', name='security_access_logs_user_id_fkey'),
        PrimaryKeyConstraint('id', name='security_access_logs_pkey'),
        Index('idx_security_logs_created', 'created_at'),
        Index('idx_security_logs_event', 'event_type', 'created_at')
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)
    http_method: Mapped[str] = mapped_column(String(10), nullable=False)
    request_path: Mapped[str] = mapped_column(String(300), nullable=False)
    http_status: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('now()'))
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid)
    ip_address: Mapped[Optional[object]] = mapped_column(INET)
    user_agent: Mapped[Optional[str]] = mapped_column(String(300))
    detail: Mapped[Optional[str]] = mapped_column(String(500))

    user: Mapped[Optional['Users']] = relationship('Users', back_populates='security_access_logs')


class UserQuotaOverrides(Base):
    __tablename__ = 'user_quota_overrides'
    __table_args__ = (
        CheckConstraint('daily_check_limit > 0 AND max_citations_per_check > 0 AND max_citations_per_check <= 50', name='ck_user_quota_override_limits'),
        ForeignKeyConstraint(['updated_by'], ['users.id'], ondelete='SET NULL', name='user_quota_overrides_updated_by_fkey'),
        ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE', name='user_quota_overrides_user_id_fkey'),
        PrimaryKeyConstraint('user_id', name='user_quota_overrides_pkey')
    )

    user_id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    daily_check_limit: Mapped[int] = mapped_column(Integer, nullable=False)
    max_citations_per_check: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text('50'))
    reason: Mapped[str] = mapped_column(String(300), nullable=False)
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('now()'))
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid)

    users: Mapped[Optional['Users']] = relationship('Users', foreign_keys=[updated_by], back_populates='user_quota_overrides_updated_by')


class UserSessions(Base):
    __tablename__ = 'user_sessions'
    __table_args__ = (
        ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE', name='user_sessions_user_id_fkey'),
        PrimaryKeyConstraint('id', name='user_sessions_pkey'),
        UniqueConstraint('refresh_token_hash', name='user_sessions_refresh_token_hash_key'),
        Index('idx_user_sessions_user_active', 'user_id', postgresql_where='(revoked_at IS NULL)')
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, server_default=text('gen_random_uuid()'))
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    refresh_token_hash: Mapped[str] = mapped_column(CHAR(64), nullable=False)
    expires_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('now()'))
    user_agent: Mapped[Optional[str]] = mapped_column(String(300))
    ip_address: Mapped[Optional[object]] = mapped_column(INET)
    revoked_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime(True))

    user: Mapped['Users'] = relationship('Users', back_populates='user_sessions')


class Checks(Base):
    __tablename__ = 'checks'
    __table_args__ = (
        CheckConstraint('citation_count >= 0 AND citation_count <= 50', name='ck_checks_citation_count'),
        CheckConstraint("llm_consent_given = true OR status = 'initialized'::check_status_enum", name='ck_checks_consent'),
        CheckConstraint('progress_percent >= 0 AND progress_percent <= 100', name='ck_checks_progress'),
        CheckConstraint('word_count >= 0 AND word_count <= 10000', name='ck_checks_word_count'),
        ForeignKeyConstraint(['batch_id'], ['batches.id'], ondelete='SET NULL', name='checks_batch_id_fkey'),
        ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE', name='checks_user_id_fkey'),
        PrimaryKeyConstraint('id', name='checks_pkey'),
        UniqueConstraint('check_code', name='checks_check_code_key'),
        Index('idx_checks_batch', 'batch_id', postgresql_where='(batch_id IS NOT NULL)'),
        Index('idx_checks_status', 'status'),
        Index('idx_checks_user_created', 'user_id', 'created_at')
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, server_default=text('gen_random_uuid()'))
    check_code: Mapped[str] = mapped_column(String(30), nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    input_type: Mapped[InputTypeEnum] = mapped_column(Enum(InputTypeEnum, values_callable=lambda cls: [member.value for member in cls], name='input_type_enum'), nullable=False)
    risk_mode: Mapped[RiskModeEnum] = mapped_column(Enum(RiskModeEnum, values_callable=lambda cls: [member.value for member in cls], name='risk_mode_enum'), nullable=False, server_default=text("'normal'::risk_mode_enum"))
    llm_consent_given: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('false'))
    status: Mapped[CheckStatusEnum] = mapped_column(Enum(CheckStatusEnum, values_callable=lambda cls: [member.value for member in cls], name='check_status_enum'), nullable=False, server_default=text("'initialized'::check_status_enum"))
    progress_percent: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default=text('0'))
    word_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text('0'))
    citation_count: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default=text('0'))
    summary_json: Mapped[object] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    quota_deducted: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('false'))
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('now()'))
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('now()'))
    batch_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid)
    current_stage: Mapped[Optional[str]] = mapped_column(String(40))
    raw_text_snapshot: Mapped[Optional[str]] = mapped_column(Text)
    llm_model_version: Mapped[Optional[str]] = mapped_column(String(80))
    prompt_version: Mapped[Optional[str]] = mapped_column(String(40))
    pdf_sha256: Mapped[Optional[str]] = mapped_column(CHAR(64))
    error_message: Mapped[Optional[str]] = mapped_column(String(500))
    files_purged_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime(True))
    verified_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime(True))

    batch: Mapped[Optional['Batches']] = relationship('Batches', back_populates='checks')
    user: Mapped['Users'] = relationship('Users', back_populates='checks')
    api_usage_logs: Mapped[list['ApiUsageLogs']] = relationship('ApiUsageLogs', back_populates='check')
    check_items: Mapped[list['CheckItems']] = relationship('CheckItems', back_populates='check')
    uploaded_files: Mapped[list['UploadedFiles']] = relationship('UploadedFiles', back_populates='check')


class ApiUsageLogs(Base):
    __tablename__ = 'api_usage_logs'
    __table_args__ = (
        CheckConstraint('prompt_tokens >= 0 AND completion_tokens >= 0 AND estimated_cost_usd >= 0::numeric AND latency_ms >= 0', name='ck_api_usage_non_negative'),
        ForeignKeyConstraint(['check_id'], ['checks.id'], ondelete='SET NULL', name='api_usage_logs_check_id_fkey'),
        PrimaryKeyConstraint('id', name='api_usage_logs_pkey'),
        Index('idx_api_usage_check', 'check_id', postgresql_where='(check_id IS NOT NULL)'),
        Index('idx_api_usage_created_provider', 'created_at', 'provider')
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    provider: Mapped[ApiProviderEnum] = mapped_column(Enum(ApiProviderEnum, values_callable=lambda cls: [member.value for member in cls], name='api_provider_enum'), nullable=False)
    model_or_endpoint: Mapped[str] = mapped_column(String(120), nullable=False)
    prompt_tokens: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text('0'))
    completion_tokens: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text('0'))
    estimated_cost_usd: Mapped[decimal.Decimal] = mapped_column(Numeric(10, 6), nullable=False, server_default=text('0'))
    cache_hit: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('false'))
    latency_ms: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text('0'))
    is_success: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('true'))
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('now()'))
    check_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid)
    http_status: Mapped[Optional[int]] = mapped_column(SmallInteger)
    error_code: Mapped[Optional[str]] = mapped_column(String(60))

    check: Mapped[Optional['Checks']] = relationship('Checks', back_populates='api_usage_logs')


class CheckItems(Base):
    __tablename__ = 'check_items'
    __table_args__ = (
        CheckConstraint('char_start >= 0 AND char_end > char_start', name='ck_check_items_char_range'),
        CheckConstraint('item_order >= 1', name='ck_check_items_order'),
        CheckConstraint('similarity_score IS NULL OR similarity_score >= 0::numeric AND similarity_score <= 100::numeric', name='ck_check_items_similarity'),
        CheckConstraint("verification_layer <> 3 OR label <> 'verified'::verification_label_enum", name='ck_check_items_qd5_layer3_never_verified'),
        CheckConstraint('verification_layer = ANY (ARRAY[1, 2, 3])', name='ck_check_items_layer'),
        ForeignKeyConstraint(['check_id'], ['checks.id'], ondelete='CASCADE', name='check_items_check_id_fkey'),
        ForeignKeyConstraint(['known_citation_id'], ['known_citations.id'], ondelete='SET NULL', name='check_items_known_citation_id_fkey'),
        ForeignKeyConstraint(['reason_code'], ['reason_codes.code'], name='check_items_reason_code_fkey'),
        PrimaryKeyConstraint('id', name='check_items_pkey'),
        UniqueConstraint('check_id', 'item_order', name='uq_check_items_check_order'),
        Index('idx_check_items_check_label', 'check_id', 'label'),
        Index('idx_check_items_detail_gin', 'verification_detail', postgresql_using='gin')
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, server_default=text('gen_random_uuid()'))
    check_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    item_order: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    item_type: Mapped[ItemTypeEnum] = mapped_column(Enum(ItemTypeEnum, values_callable=lambda cls: [member.value for member in cls], name='item_type_enum'), nullable=False)
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    char_start: Mapped[int] = mapped_column(Integer, nullable=False)
    char_end: Mapped[int] = mapped_column(Integer, nullable=False)
    verification_layer: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    label: Mapped[VerificationLabelEnum] = mapped_column(Enum(VerificationLabelEnum, values_callable=lambda cls: [member.value for member in cls], name='verification_label_enum'), nullable=False)
    reason_code: Mapped[str] = mapped_column(String(40), nullable=False)
    reason_text_vi: Mapped[str] = mapped_column(String(500), nullable=False)
    extracted_fields: Mapped[object] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    verification_detail: Mapped[object] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('now()'))
    source_url: Mapped[Optional[str]] = mapped_column(String(1000))
    known_citation_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid)
    similarity_score: Mapped[Optional[decimal.Decimal]] = mapped_column(Numeric(5, 2))

    check: Mapped['Checks'] = relationship('Checks', back_populates='check_items')
    known_citation: Mapped[Optional['KnownCitations']] = relationship('KnownCitations', back_populates='check_items')
    reason_codes: Mapped['ReasonCodes'] = relationship('ReasonCodes', back_populates='check_items')
    feedbacks: Mapped[list['Feedbacks']] = relationship('Feedbacks', back_populates='check_item')


class UploadedFiles(Base):
    __tablename__ = 'uploaded_files'
    __table_args__ = (
        CheckConstraint('file_size_bytes > 0 AND file_size_bytes <= 10485760', name='ck_uploaded_files_size'),
        CheckConstraint("mime_type::text = ANY (ARRAY['application/pdf'::character varying, 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'::character varying, 'text/plain'::character varying]::text[])", name='ck_uploaded_files_mime'),
        ForeignKeyConstraint(['check_id'], ['checks.id'], ondelete='CASCADE', name='uploaded_files_check_id_fkey'),
        ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE', name='uploaded_files_user_id_fkey'),
        PrimaryKeyConstraint('id', name='uploaded_files_pkey'),
        UniqueConstraint('storage_path', name='uploaded_files_storage_path_key'),
        Index('idx_uploaded_files_check', 'check_id'),
        Index('idx_uploaded_files_expiry', 'expires_at', postgresql_where='(deleted_at IS NULL)')
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, server_default=text('gen_random_uuid()'))
    check_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    file_kind: Mapped[UploadedFileKindEnum] = mapped_column(Enum(UploadedFileKindEnum, values_callable=lambda cls: [member.value for member in cls], name='uploaded_file_kind_enum'), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    storage_path: Mapped[str] = mapped_column(String(500), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    sha256_checksum: Mapped[str] = mapped_column(CHAR(64), nullable=False)
    has_text_layer: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('true'))
    expires_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('now()'))
    deleted_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime(True))

    check: Mapped['Checks'] = relationship('Checks', back_populates='uploaded_files')
    user: Mapped['Users'] = relationship('Users', back_populates='uploaded_files')


class Feedbacks(Base):
    __tablename__ = 'feedbacks'
    __table_args__ = (
        CheckConstraint('length(TRIM(BOTH FROM explanation)) >= 10', name='ck_feedbacks_explanation_len'),
        CheckConstraint("review_decision IS NULL OR (review_decision::text = ANY (ARRAY['confirm_ghost'::character varying, 'confirm_real'::character varying, 'reject'::character varying]::text[]))", name='ck_feedbacks_decision'),
        CheckConstraint("review_decision::text <> 'reject'::text OR review_note IS NOT NULL AND length(TRIM(BOTH FROM review_note)) > 0", name='ck_feedbacks_reject_note'),
        ForeignKeyConstraint(['check_item_id'], ['check_items.id'], ondelete='CASCADE', name='feedbacks_check_item_id_fkey'),
        ForeignKeyConstraint(['locked_by'], ['users.id'], ondelete='SET NULL', name='feedbacks_locked_by_fkey'),
        ForeignKeyConstraint(['reviewed_by'], ['users.id'], ondelete='SET NULL', name='feedbacks_reviewed_by_fkey'),
        ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='SET NULL', name='feedbacks_user_id_fkey'),
        PrimaryKeyConstraint('id', name='feedbacks_pkey'),
        UniqueConstraint('check_item_id', 'user_id', name='uq_feedbacks_item_user'),
        UniqueConstraint('feedback_code', name='feedbacks_feedback_code_key'),
        Index('idx_feedbacks_locked', 'locked_at', postgresql_where="(status = 'reviewing'::feedback_status_enum)"),
        Index('idx_feedbacks_status_created', 'status', 'created_at')
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, server_default=text('gen_random_uuid()'))
    feedback_code: Mapped[str] = mapped_column(String(30), nullable=False)
    check_item_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    error_type: Mapped[FeedbackErrorTypeEnum] = mapped_column(Enum(FeedbackErrorTypeEnum, values_callable=lambda cls: [member.value for member in cls], name='feedback_error_type_enum'), nullable=False)
    explanation: Mapped[str] = mapped_column(String(1000), nullable=False)
    status: Mapped[FeedbackStatusEnum] = mapped_column(Enum(FeedbackStatusEnum, values_callable=lambda cls: [member.value for member in cls], name='feedback_status_enum'), nullable=False, server_default=text("'pending'::feedback_status_enum"))
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('now()'))
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('now()'))
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid)
    evidence_url: Mapped[Optional[str]] = mapped_column(String(1000))
    locked_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid)
    locked_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime(True))
    reviewed_by: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid)
    review_decision: Mapped[Optional[str]] = mapped_column(String(30))
    review_note: Mapped[Optional[str]] = mapped_column(String(1000))
    reviewed_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime(True))

    check_item: Mapped['CheckItems'] = relationship('CheckItems', back_populates='feedbacks')
    users: Mapped[Optional['Users']] = relationship('Users', foreign_keys=[locked_by], back_populates='feedbacks_locked_by')
    users_: Mapped[Optional['Users']] = relationship('Users', foreign_keys=[reviewed_by], back_populates='feedbacks_reviewed_by')
    user: Mapped[Optional['Users']] = relationship('Users', foreign_keys=[user_id], back_populates='feedbacks_user')
