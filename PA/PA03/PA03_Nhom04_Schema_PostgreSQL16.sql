-- ==============================================================================
-- ĐỒ ÁN PA03: TÀI LIỆU THIẾT KẾ HỆ THỐNG VERICITE
-- PHẦN VIỆC TV4: VƯƠNG HỮU KHANG (MSSV: 24120070) - NHÓM 04
-- Mục 4: Thiết kế dữ liệu — Lược đồ 16 bảng PostgreSQL 16 + Dữ liệu khởi tạo
-- Tham chiếu: PA02_Nhom04_PhanTichYeuCau.md, phan-cong-nhom-PA03-PA04.md
-- Đồng bộ giả định: GĐ-02, GĐ-03, GĐ-05, GĐ-06, GĐ-08, GĐ-09, GĐ-10, GĐ-11
-- ==============================================================================

CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- ------------------------------------------------------------------------------
-- 0. ĐỊNH NGHĨA CÁC KIỂU LIỆT KÊ (ENUM) ĐỒNG BỘ 4 SƠ ĐỒ TRẠNG THÁI PA02
-- ------------------------------------------------------------------------------

CREATE TYPE user_role_enum AS ENUM (
    'student',      -- Sinh viên (mặc định khi đăng ký U001)
    'lecturer',     -- Giảng viên (có quyền kiểm tra hàng loạt U009)
    'moderator',    -- Kiểm duyệt viên (U011, U012)
    'admin'         -- Quản trị viên (U013, U014, U015)
);

-- Khớp Bảng 4.23 PA02 (Sơ đồ trạng thái Tài khoản người dùng)
-- Ghi chú GĐ-09: trạng thái "Đã xóa" được thực hiện bằng xóa hẳn (HARD DELETE)
CREATE TYPE user_status_enum AS ENUM (
    'unverified',        -- Chưa kích hoạt (chờ xác thực email trong 24h - U016)
    'active',            -- Đang hoạt động
    'locked_temporary',  -- Bị khóa tạm thời 15 phút (sai mật khẩu 5 lần - QĐ9)
    'locked_permanent'   -- Bị khóa vĩnh viễn bởi Quản trị viên (U013)
);

CREATE TYPE email_token_type_enum AS ENUM (
    'activation',        -- Kích hoạt tài khoản (hiệu lực 24h - U016)
    'password_reset'     -- Đặt lại mật khẩu (hiệu lực 30 phút - U017)
);

CREATE TYPE risk_mode_enum AS ENUM (
    'normal',            -- Thông thường (ngưỡng câu trích 90% - QĐ6, QĐ7)
    'strict_academic'    -- Học thuật nghiêm ngặt (ngưỡng 95%, ưu tiên mục cần xử lý)
);

CREATE TYPE input_type_enum AS ENUM (
    'paste_text',        -- Dán văn bản trực tiếp (BM1)
    'file_upload'        -- Tải tệp PDF/DOCX/TXT (BM1)
);

-- Khớp Bảng 4.21 PA02 (Sơ đồ trạng thái Lượt kiểm tra) & GĐ-03
CREATE TYPE check_status_enum AS ENUM (
    'initialized',       -- Khởi tạo
    'queued',            -- Đang chờ xử lý (trong hàng đợi Celery)
    'extracting',        -- Đang bóc tách thông tin (Regex DOI + LLM JSON Schema)
    'verifying',         -- Đang kiểm chứng (Lớp 1, Lớp 2, Lớp 3 tất định)
    'completed',         -- Hoàn tất (dùng thử hoặc vừa xong)
    'archived',          -- Đã lưu trữ (lưu lịch sử cá nhân - U008)
    'failed'             -- Lỗi xử lý (hoàn trả hạn mức - NFR-08)
);

CREATE TYPE batch_status_enum AS ENUM (
    'queued',            -- Đang chờ xử lý
    'processing',        -- Đang xử lý từng tệp
    'completed',         -- Hoàn tất toàn bộ (có thể có tệp lỗi cục bộ - QĐ3)
    'failed'             -- Lỗi nghiêm trọng toàn đợt
);

CREATE TYPE uploaded_file_kind_enum AS ENUM (
    'submission',        -- Văn bản cần kiểm tra (PDF/DOCX/TXT <= 10MB)
    'source_document'    -- Tài liệu nguồn đối chiếu Lớp 2 (U005)
);

CREATE TYPE item_type_enum AS ENUM (
    'citation',          -- Trích dẫn tài liệu tham khảo (Lớp 1)
    'quote',             -- Câu trích nguyên văn (Lớp 2)
    'claim'              -- Nhận định học thuật thiếu nguồn (Lớp 3)
);

-- Khớp QĐ4: đúng 3 nhãn chuẩn học thuật
CREATE TYPE verification_label_enum AS ENUM (
    'verified',          -- Đã xác minh (Xanh lá #15803D)
    'unverified',        -- Chưa xác minh được (Vàng/Cam #B45309)
    'conflicted'         -- Mâu thuẫn với nguồn (Đỏ #B91C1C)
);

CREATE TYPE feedback_error_type_enum AS ENUM (
    'wrong_label',       -- Nhãn sai
    'wrong_source',      -- Nguồn đối chiếu sai
    'other'              -- Khác
);

-- Khớp Bảng 4.22 PA02 (Sơ đồ trạng thái Phiếu báo lỗi kết quả)
CREATE TYPE feedback_status_enum AS ENUM (
    'pending',           -- Chờ duyệt (QĐ10)
    'reviewing',         -- Đang thẩm định (khóa 30 phút theo GĐ-11)
    'accepted',          -- Đã chấp nhận (trạng thái chuyển tiếp cập nhật kho)
    'rejected',          -- Đã từ chối (bắt buộc có lý do tiếng Việt)
    'closed'             -- Đã đóng (hoàn tất Audit log & thông báo)
);

CREATE TYPE citation_list_type_enum AS ENUM (
    'ghost',             -- Kho trích dẫn ma (đã xác nhận bịa)
    'verified_real'      -- Danh sách trích dẫn thật đã xác nhận (bắt buộc bằng chứng)
);

-- Khớp Bảng 4.24 PA02 (Sơ đồ trạng thái Bản ghi trích dẫn trong kho)
CREATE TYPE known_citation_status_enum AS ENUM (
    'confirmed_ghost',   -- Đã xác nhận ma
    'verified_real',     -- Đã xác minh thật
    'disputed',          -- Nghi ngờ sai lệch (đang có phiếu báo lỗi thẩm định)
    'removed'            -- Đã gỡ bỏ (soft-delete để giữ vết Audit log - U012)
);

CREATE TYPE api_provider_enum AS ENUM (
    'llm',               -- Nhà cung cấp LLM (OpenAI / Gemini / Claude qua Adapter)
    'crossref',          -- CrossRef REST API
    'semantic_scholar',  -- Semantic Scholar Academic Graph API
    'openalex'           -- OpenAlex API
);

-- ------------------------------------------------------------------------------
-- 1. BẢNG users — Tài khoản người dùng (U001, U002, U013, U016–U018, QĐ9, GĐ-09)
-- ------------------------------------------------------------------------------
CREATE TABLE users (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email               VARCHAR(255) NOT NULL UNIQUE,
    full_name           VARCHAR(120) NOT NULL,
    password_hash       VARCHAR(255) NOT NULL, -- Băm Argon2id có salt ngẫu nhiên (NFR-04)
    role                user_role_enum NOT NULL DEFAULT 'student',
    status              user_status_enum NOT NULL DEFAULT 'unverified',
    failed_login_count  SMALLINT NOT NULL DEFAULT 0,
    locked_until        TIMESTAMPTZ NULL,      -- Mốc hết hạn khóa tạm thời 15 phút (QĐ9)
    activated_at        TIMESTAMPTZ NULL,
    last_login_at       TIMESTAMPTZ NULL,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_users_failed_login CHECK (failed_login_count >= 0 AND failed_login_count <= 20),
    CONSTRAINT ck_users_email_format CHECK (POSITION('@' IN email) > 1)
);

CREATE INDEX idx_users_role_status ON users (role, status);

-- ------------------------------------------------------------------------------
-- 2. BẢNG email_tokens — Token kích hoạt 24h & đặt lại mật khẩu 30p (U016, U017)
-- ------------------------------------------------------------------------------
CREATE TABLE email_tokens (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash          CHAR(64) NOT NULL UNIQUE, -- SHA-256 của token gửi qua email
    token_type          email_token_type_enum NOT NULL,
    expires_at          TIMESTAMPTZ NOT NULL,     -- 24h (activation) hoặc 30p (password_reset)
    used_at             TIMESTAMPTZ NULL,         -- Đảm bảo dùng 1 lần (FR-18)
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_email_tokens_expiry CHECK (expires_at > created_at)
);

CREATE INDEX idx_email_tokens_user_type ON email_tokens (user_id, token_type);

-- ------------------------------------------------------------------------------
-- 3. BẢNG user_sessions — Phiên JWT phục vụ đăng xuất & thu hồi tức thì (U002, U013, U017)
-- ------------------------------------------------------------------------------
CREATE TABLE user_sessions (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    refresh_token_hash  CHAR(64) NOT NULL UNIQUE,
    user_agent          VARCHAR(300) NULL,
    ip_address          INET NULL,
    expires_at          TIMESTAMPTZ NOT NULL,
    revoked_at          TIMESTAMPTZ NULL,         -- Khác NULL khi đăng xuất / bị khóa / đổi mật khẩu
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_user_sessions_user_active ON user_sessions (user_id) WHERE revoked_at IS NULL;

-- ------------------------------------------------------------------------------
-- 4. BẢNG role_quotas — Hạn mức mặc định theo vai trò (QĐ1–QĐ3, GĐ-06, U014, S15)
-- ------------------------------------------------------------------------------
CREATE TABLE role_quotas (
    role                user_role_enum PRIMARY KEY,
    daily_check_limit   INT NOT NULL,             -- SV: 10; GV/Mod/Admin: 20 (GĐ-06)
    max_citations_per_check INT NOT NULL DEFAULT 50, -- QĐ2: tối đa 50 trích dẫn/lượt
    max_words_per_check INT NOT NULL DEFAULT 10000,  -- QĐ2: tối đa 10.000 từ/lượt
    max_file_size_mb    SMALLINT NOT NULL DEFAULT 10,-- QĐ2: tối đa 10 MB/tệp
    max_batch_files     SMALLINT NOT NULL DEFAULT 0, -- QĐ3: Giảng viên = 30 tệp/đợt
    updated_by          UUID NULL REFERENCES users(id) ON DELETE SET NULL,
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_role_quotas_positive CHECK (
        daily_check_limit > 0
        AND max_citations_per_check > 0 AND max_citations_per_check <= 50
        AND max_words_per_check > 0 AND max_words_per_check <= 10000
        AND max_file_size_mb > 0 AND max_file_size_mb <= 10
        AND max_batch_files >= 0 AND max_batch_files <= 30
    )
);

-- ------------------------------------------------------------------------------
-- 5. BẢNG user_quota_overrides — Hạn mức riêng theo tài khoản cá biệt (U014, S15)
-- ------------------------------------------------------------------------------
CREATE TABLE user_quota_overrides (
    user_id                 UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    daily_check_limit       INT NOT NULL,
    max_citations_per_check INT NOT NULL DEFAULT 50,
    reason                  VARCHAR(300) NOT NULL,
    updated_by              UUID NULL REFERENCES users(id) ON DELETE SET NULL,
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_user_quota_override_limits CHECK (
        daily_check_limit > 0
        AND max_citations_per_check > 0 AND max_citations_per_check <= 50
    )
);

-- ------------------------------------------------------------------------------
-- 6. BẢNG batches — Đợt kiểm tra hàng loạt của Giảng viên (U009, QĐ3, GĐ-10, S10)
-- ------------------------------------------------------------------------------
CREATE TABLE batches (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    batch_code          VARCHAR(30) NOT NULL UNIQUE, -- Ví dụ: VB-2026-00012
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title               VARCHAR(150) NOT NULL,
    risk_mode           risk_mode_enum NOT NULL DEFAULT 'normal',
    total_files         SMALLINT NOT NULL,
    completed_files     SMALLINT NOT NULL DEFAULT 0,
    failed_files        SMALLINT NOT NULL DEFAULT 0,
    status              batch_status_enum NOT NULL DEFAULT 'queued',
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at        TIMESTAMPTZ NULL,
    CONSTRAINT ck_batches_total_files CHECK (total_files >= 1 AND total_files <= 30),
    CONSTRAINT ck_batches_progress CHECK (
        completed_files >= 0 AND failed_files >= 0
        AND (completed_files + failed_files) <= total_files
    )
);

CREATE INDEX idx_batches_user_created ON batches (user_id, created_at DESC);

-- ------------------------------------------------------------------------------
-- 7. BẢNG checks — Lượt kiểm tra (U004–U009, BM1, BM2, GĐ-02, GĐ-03, GĐ-10, NFR-06)
-- ------------------------------------------------------------------------------
CREATE TABLE checks (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    check_code          VARCHAR(30) NOT NULL UNIQUE, -- Check ID hiển thị: VC-2026-00042 (BM2, GĐ-02)
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    batch_id            UUID NULL REFERENCES batches(id) ON DELETE SET NULL, -- GĐ-10: mỗi tệp batch là 1 lượt
    title               VARCHAR(150) NOT NULL,
    input_type          input_type_enum NOT NULL,
    risk_mode           risk_mode_enum NOT NULL DEFAULT 'normal',
    llm_consent_given   BOOLEAN NOT NULL DEFAULT FALSE, -- BM1 mục 7: xác nhận gửi LLM
    status              check_status_enum NOT NULL DEFAULT 'initialized',
    current_stage       VARCHAR(40) NULL,               -- Tách thông tin / Tra cứu / So khớp / Tổng hợp (S05)
    progress_percent    SMALLINT NOT NULL DEFAULT 0,
    word_count          INT NOT NULL DEFAULT 0,
    citation_count      SMALLINT NOT NULL DEFAULT 0,
    summary_json        JSONB NOT NULL DEFAULT '{}'::jsonb, -- Tổng mục và số lượng 3 nhãn (BM2 Phần 2)
    raw_text_snapshot   TEXT NULL,                      -- Văn bản gốc phục vụ tô màu (bị xóa khi dọn tệp 30 ngày nếu nhạy cảm)
    llm_model_version   VARCHAR(80) NULL,               -- Truy vết NFR-06 (vd: gpt-4o-mini-2024-07-18)
    prompt_version      VARCHAR(40) NULL,               -- Truy vết NFR-06 (vd: extract-v1.2)
    pdf_sha256          CHAR(64) NULL,                  -- Mã băm toàn vẹn xác thực PDF (GĐ-02)
    error_message       VARCHAR(500) NULL,              -- Lý do nếu status = 'failed' (NFR-08)
    quota_deducted      BOOLEAN NOT NULL DEFAULT FALSE, -- Đảm bảo hoàn/không trừ hạn mức khi lỗi hệ thống
    files_purged_at     TIMESTAMPTZ NULL,               -- GĐ-03: mốc đã xóa tệp sau 30 ngày, vẫn giữ báo cáo
    verified_at         TIMESTAMPTZ NULL,               -- Thời điểm hoàn tất kiểm chứng (NFR-06)
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_checks_consent CHECK (llm_consent_given = TRUE OR status = 'initialized'),
    CONSTRAINT ck_checks_progress CHECK (progress_percent BETWEEN 0 AND 100),
    CONSTRAINT ck_checks_word_count CHECK (word_count >= 0 AND word_count <= 10000),
    CONSTRAINT ck_checks_citation_count CHECK (citation_count >= 0 AND citation_count <= 50)
);

CREATE INDEX idx_checks_user_created ON checks (user_id, created_at DESC);
CREATE INDEX idx_checks_batch ON checks (batch_id) WHERE batch_id IS NOT NULL;
CREATE INDEX idx_checks_status ON checks (status);

-- ------------------------------------------------------------------------------
-- 8. BẢNG uploaded_files — Tệp tải lên & chính sách dọn 30 ngày (U004, U005, QĐ8, GĐ-03)
-- ------------------------------------------------------------------------------
CREATE TABLE uploaded_files (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    check_id            UUID NOT NULL REFERENCES checks(id) ON DELETE CASCADE,
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    file_kind           uploaded_file_kind_enum NOT NULL,
    original_filename   VARCHAR(255) NOT NULL,
    storage_path        VARCHAR(500) NOT NULL UNIQUE, -- Lưu ngoài webroot (/var/vericite/uploads/...)
    mime_type           VARCHAR(100) NOT NULL,
    file_size_bytes     INT NOT NULL,
    sha256_checksum     CHAR(64) NOT NULL,
    has_text_layer      BOOLEAN NOT NULL DEFAULT TRUE, -- Phát hiện PDF scan (FR-03, U005)
    expires_at          TIMESTAMPTZ NOT NULL,          -- created_at + INTERVAL '30 days' (QĐ8, GĐ-03)
    deleted_at          TIMESTAMPTZ NULL,              -- Mốc cron job đã xóa vật lý tệp (GĐ-03)
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_uploaded_files_size CHECK (file_size_bytes > 0 AND file_size_bytes <= 10485760), -- <= 10 MB
    CONSTRAINT ck_uploaded_files_mime CHECK (
        mime_type IN (
            'application/pdf',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'text/plain'
        )
    )
);

CREATE INDEX idx_uploaded_files_expiry ON uploaded_files (expires_at) WHERE deleted_at IS NULL;
CREATE INDEX idx_uploaded_files_check ON uploaded_files (check_id);

-- ------------------------------------------------------------------------------
-- 9. BẢNG reason_codes — Danh mục mã lý do chuẩn dạng L1-SAI-TRUONG (GĐ-05, QĐ4, BM2)
-- ------------------------------------------------------------------------------
CREATE TABLE reason_codes (
    code                VARCHAR(40) PRIMARY KEY,  -- Dạng L{1|2|3}-{TEN-LY-DO} theo GĐ-05
    layer               SMALLINT NOT NULL,        -- 1, 2 hoặc 3
    default_label       verification_label_enum NOT NULL,
    severity_rank       SMALLINT NOT NULL,        -- 1 (cao nhất) -> 5 (thấp nhất) để xếp báo cáo S06/S18
    title_vi            VARCHAR(150) NOT NULL,
    description_vi      VARCHAR(500) NOT NULL,
    legacy_bm2_code     VARCHAR(20) NULL,         -- Ánh xạ đồng bộ với mã ví dụ cũ trong BM2 PA02
    CONSTRAINT ck_reason_codes_layer CHECK (layer IN (1, 2, 3)),
    CONSTRAINT ck_reason_codes_severity CHECK (severity_rank BETWEEN 1 AND 5)
);

-- ------------------------------------------------------------------------------
-- 10. BẢNG known_citations — Kho trích dẫn ma & Danh sách trích dẫn thật (U011, U012, QĐ10)
-- ------------------------------------------------------------------------------
CREATE TABLE known_citations (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    fingerprint_hash    CHAR(64) NOT NULL UNIQUE, -- SHA-256(normalize(title)|first_author_last|year)
    list_type           citation_list_type_enum NOT NULL,
    status              known_citation_status_enum NOT NULL,
    normalized_title    VARCHAR(500) NOT NULL,
    authors_text        VARCHAR(500) NOT NULL,
    publish_year        SMALLINT NULL,
    venue               VARCHAR(300) NULL,
    doi                 VARCHAR(150) NULL,
    raw_citation_sample TEXT NOT NULL,
    evidence_url        VARCHAR(1000) NULL,       -- Bắt buộc khi list_type = 'verified_real' (QĐ10)
    evidence_note       VARCHAR(500) NULL,
    created_by          UUID NULL REFERENCES users(id) ON DELETE SET NULL, -- GĐ-09
    updated_by          UUID NULL REFERENCES users(id) ON DELETE SET NULL,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_known_citations_year CHECK (publish_year IS NULL OR (publish_year BETWEEN 1800 AND 2100)),
    CONSTRAINT ck_known_citations_verified_evidence CHECK (
        list_type <> 'verified_real' OR (evidence_url IS NOT NULL AND LENGTH(TRIM(evidence_url)) > 0)
    )
);

CREATE INDEX idx_known_citations_type_status ON known_citations (list_type, status);
CREATE INDEX idx_known_citations_doi ON known_citations (doi) WHERE doi IS NOT NULL;

-- ------------------------------------------------------------------------------
-- 11. BẢNG check_items — Chi tiết từng mục trích dẫn/câu trích/nhận định (FR-04..09, BM2)
-- ------------------------------------------------------------------------------
CREATE TABLE check_items (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    check_id            UUID NOT NULL REFERENCES checks(id) ON DELETE CASCADE,
    item_order          SMALLINT NOT NULL,        -- STT #01, #02... trên báo cáo (BM2)
    item_type           item_type_enum NOT NULL,
    raw_text            TEXT NOT NULL,            -- Nguyên văn bám sát vị trí ký tự (FR-04)
    char_start          INT NOT NULL,
    char_end            INT NOT NULL,
    verification_layer  SMALLINT NOT NULL,        -- Lớp 1, 2 hoặc 3
    label               verification_label_enum NOT NULL,
    reason_code         VARCHAR(40) NOT NULL REFERENCES reason_codes(code),
    reason_text_vi      VARCHAR(500) NOT NULL,    -- Câu giải thích cụ thể tiếng Việt (NFR-06)
    source_url          VARCHAR(1000) NULL,       -- URL/DOI mở được cho mục Đã xác minh Lớp 1 (NFR-06)
    known_citation_id   UUID NULL REFERENCES known_citations(id) ON DELETE SET NULL,
    similarity_score    NUMERIC(5,2) NULL,        -- Độ tương đồng % Lớp 2 (0.00 - 100.00) theo QĐ6
    extracted_fields    JSONB NOT NULL DEFAULT '{}'::jsonb, -- Tác giả, năm, tiêu đề, DOI / từ khóa Lớp 3
    verification_detail JSONB NOT NULL DEFAULT '{}'::jsonb, -- Sai lệch trường, diff tô sáng, 5 gợi ý Lớp 3
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_check_items_order CHECK (item_order >= 1),
    CONSTRAINT ck_check_items_char_range CHECK (char_start >= 0 AND char_end > char_start),
    CONSTRAINT ck_check_items_layer CHECK (verification_layer IN (1, 2, 3)),
    CONSTRAINT ck_check_items_similarity CHECK (similarity_score IS NULL OR (similarity_score >= 0 AND similarity_score <= 100)),
    -- Bảo vệ cứng QĐ5 ở tầng CSDL: Lớp 3 không bao giờ được gán nhãn 'verified'
    CONSTRAINT ck_check_items_qd5_layer3_never_verified CHECK (
        verification_layer <> 3 OR label <> 'verified'
    ),
    CONSTRAINT uq_check_items_check_order UNIQUE (check_id, item_order)
);

CREATE INDEX idx_check_items_check_label ON check_items (check_id, label);
CREATE INDEX idx_check_items_detail_gin ON check_items USING GIN (verification_detail);

-- ------------------------------------------------------------------------------
-- 12. BẢNG feedbacks — Phiếu báo lỗi kết quả (U010, U011, QĐ10, GĐ-08, GĐ-09, GĐ-11)
-- ------------------------------------------------------------------------------
CREATE TABLE feedbacks (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    feedback_code       VARCHAR(30) NOT NULL UNIQUE, -- Ví dụ: FB-2026-00018
    check_item_id       UUID NOT NULL REFERENCES check_items(id) ON DELETE CASCADE,
    user_id             UUID NULL REFERENCES users(id) ON DELETE SET NULL, -- GĐ-09: giữ phiếu khi user xóa tài khoản
    error_type          feedback_error_type_enum NOT NULL,
    suggestion          VARCHAR(500) NULL,           -- GĐ-08: trường Đề xuất (tùy chọn)
    explanation         VARCHAR(1000) NOT NULL,      -- Giải trình bắt buộc 10..1000 ký tự (S07)
    evidence_url        VARCHAR(1000) NULL,
    status              feedback_status_enum NOT NULL DEFAULT 'pending',
    locked_by           UUID NULL REFERENCES users(id) ON DELETE SET NULL, -- GĐ-11: Moderator đang giữ phiếu
    locked_at           TIMESTAMPTZ NULL,            -- GĐ-11: Thời điểm bắt đầu khóa 30 phút
    reviewed_by         UUID NULL REFERENCES users(id) ON DELETE SET NULL,
    review_decision     VARCHAR(30) NULL,            -- 'confirm_ghost' | 'confirm_real' | 'reject'
    review_note         VARCHAR(1000) NULL,          -- Bắt buộc khi từ chối (U011 5a)
    reviewed_at         TIMESTAMPTZ NULL,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_feedbacks_explanation_len CHECK (LENGTH(TRIM(explanation)) >= 10),
    CONSTRAINT ck_feedbacks_decision CHECK (
        review_decision IS NULL OR review_decision IN ('confirm_ghost', 'confirm_real', 'reject')
    ),
    CONSTRAINT ck_feedbacks_reject_note CHECK (
        review_decision <> 'reject' OR (review_note IS NOT NULL AND LENGTH(TRIM(review_note)) > 0)
    ),
    -- Chặn một người báo lỗi trùng trên cùng một mục (FR-14, U010 1a)
    CONSTRAINT uq_feedbacks_item_user UNIQUE (check_item_id, user_id)
);

CREATE INDEX idx_feedbacks_status_created ON feedbacks (status, created_at ASC);
CREATE INDEX idx_feedbacks_locked ON feedbacks (locked_at) WHERE status = 'reviewing';

-- ------------------------------------------------------------------------------
-- 13. BẢNG audit_logs — Nhật ký kiểm toán (QĐ10, U011–U014, U018, S13)
-- ------------------------------------------------------------------------------
CREATE TABLE audit_logs (
    id                  BIGSERIAL PRIMARY KEY,
    actor_id            UUID NULL REFERENCES users(id) ON DELETE SET NULL, -- GĐ-09
    actor_role          user_role_enum NULL,
    action              VARCHAR(60) NOT NULL,    -- vd: APPROVE_FEEDBACK_GHOST, UPDATE_QUOTA, LOCK_USER, DELETE_ACCOUNT
    target_entity       VARCHAR(50) NOT NULL,    -- vd: known_citations, feedbacks, users, role_quotas
    target_id           VARCHAR(64) NOT NULL,
    reason              VARCHAR(500) NOT NULL,   -- Bắt buộc theo QĐ10 & U012
    diff_payload        JSONB NOT NULL DEFAULT '{}'::jsonb, -- Dữ liệu trước/sau thay đổi
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_audit_logs_entity_created ON audit_logs (target_entity, created_at DESC);
CREATE INDEX idx_audit_logs_actor ON audit_logs (actor_id, created_at DESC);

-- ------------------------------------------------------------------------------
-- 14. BẢNG api_usage_logs — Nhật ký gọi LLM & CSDL học thuật (U015, S16, FR-17, NFR-10)
-- ------------------------------------------------------------------------------
CREATE TABLE api_usage_logs (
    id                  BIGSERIAL PRIMARY KEY,
    check_id            UUID NULL REFERENCES checks(id) ON DELETE SET NULL,
    provider            api_provider_enum NOT NULL,
    model_or_endpoint   VARCHAR(120) NOT NULL,   -- vd: gpt-4o-mini hoặc /works/{doi}
    prompt_tokens       INT NOT NULL DEFAULT 0,
    completion_tokens   INT NOT NULL DEFAULT 0,
    estimated_cost_usd  NUMERIC(10,6) NOT NULL DEFAULT 0, -- Chính xác tới 6 chữ số thập phân, không dùng FLOAT
    cache_hit           BOOLEAN NOT NULL DEFAULT FALSE,   -- Đo hiệu quả Redis cache (NFR-10, S16)
    http_status         SMALLINT NULL,                    -- 200, 429, 503... (NFR-08)
    latency_ms          INT NOT NULL DEFAULT 0,
    is_success          BOOLEAN NOT NULL DEFAULT TRUE,
    error_code          VARCHAR(60) NULL,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_api_usage_non_negative CHECK (
        prompt_tokens >= 0 AND completion_tokens >= 0
        AND estimated_cost_usd >= 0 AND latency_ms >= 0
    )
);

CREATE INDEX idx_api_usage_created_provider ON api_usage_logs (created_at DESC, provider);
CREATE INDEX idx_api_usage_check ON api_usage_logs (check_id) WHERE check_id IS NOT NULL;

-- ------------------------------------------------------------------------------
-- 15. BẢNG security_access_logs — Nhật ký truy cập trái quyền & bảo mật (NFR-04, NFR-05, S17)
-- ------------------------------------------------------------------------------
CREATE TABLE security_access_logs (
    id                  BIGSERIAL PRIMARY KEY,
    user_id             UUID NULL REFERENCES users(id) ON DELETE SET NULL,
    event_type          VARCHAR(50) NOT NULL,    -- UNAUTHORIZED_ACCESS, FORBIDDEN_RESOURCE, LOGIN_FAILED, ACCOUNT_LOCKED
    http_method         VARCHAR(10) NOT NULL,
    request_path        VARCHAR(300) NOT NULL,
    http_status         SMALLINT NOT NULL,       -- 401, 403, 404, 429
    ip_address          INET NULL,
    user_agent          VARCHAR(300) NULL,
    detail              VARCHAR(500) NULL,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_security_logs_created ON security_access_logs (created_at DESC);
CREATE INDEX idx_security_logs_event ON security_access_logs (event_type, created_at DESC);

-- ------------------------------------------------------------------------------
-- 16. BẢNG notifications — Thông báo kết quả duyệt báo lỗi & cảnh báo ngân sách (U010, U011, U015)
-- ------------------------------------------------------------------------------
CREATE TABLE notifications (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    notification_type   VARCHAR(40) NOT NULL,    -- FEEDBACK_ACCEPTED, FEEDBACK_REJECTED, BUDGET_ALERT_80, BATCH_DONE
    title               VARCHAR(200) NOT NULL,
    body                VARCHAR(1000) NOT NULL,
    related_entity_id   UUID NULL,
    is_read             BOOLEAN NOT NULL DEFAULT FALSE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_notifications_user_unread ON notifications (user_id, is_read, created_at DESC);

-- ==============================================================================
-- DỮ LIỆU KHỞI TẠO (SEED DATA — MỤC 4.2.6)
-- ==============================================================================

-- 1. Khởi tạo danh mục 13 mã lý do chuẩn theo GĐ-05 (đồng bộ BM2 của PA02 & S06)
INSERT INTO reason_codes (code, layer, default_label, severity_rank, title_vi, description_vi, legacy_bm2_code) VALUES
('L1-TRUNG-KHO-MA',        1, 'conflicted', 1, 'Trùng khớp Kho trích dẫn ma',
 'Trích dẫn trùng dấu vân tay với bản ghi đã được Moderator xác nhận là trích dẫn bịa trong Kho trích dẫn ma (không gọi CSDL ngoài).', NULL),
('L1-DOI-SAI-BAI',         1, 'conflicted', 1, 'DOI trỏ sang bài báo khác',
 'Mã định danh DOI tồn tại trên CrossRef nhưng siêu dữ liệu trả về thuộc về một công trình hoàn toàn khác với tiêu đề/tác giả được trích dẫn.', NULL),
('L1-SAI-TRUONG',          1, 'conflicted', 2, 'Sai lệch chi tiết trường trích dẫn',
 'Tìm thấy bài báo gốc trên CSDL học thuật nhưng một hoặc nhiều trường (tác giả, năm xuất bản, tên tạp chí/hội nghị) bị sai lệch so với bản ghi gốc.', 'C04'),
('L1-KHONG-TIM-THAY',      1, 'unverified', 2, 'Không tìm thấy trên các CSDL học thuật mở',
 'Đã tra cứu trên CrossRef, Semantic Scholar và OpenAlex nhưng không có bản ghi khớp (cảnh báo mức cao; có thể là sách, giáo trình tiếng Việt hoặc trích dẫn bịa).', 'N01'),
('L1-KHONG-TRA-CUU',       1, 'unverified', 3, 'Không thể tra cứu do sự cố dịch vụ ngoài',
 'CSDL học thuật ngoài bị lỗi mạng, quá thời gian chờ (Timeout) hoặc giới hạn tần suất (429/503) sau khi đã thử lại có giãn cách; không quy kết là bịa (NFR-08).', NULL),
('L1-KHOP-CSDL',           1, 'verified',   5, 'Khớp bản ghi CSDL học thuật',
 'Tìm thấy bài báo trên CrossRef/Semantic Scholar/OpenAlex và toàn bộ các trường cốt lõi (tác giả, năm, tiêu đề, nơi đăng, DOI) đều trùng khớp.', 'C01'),
('L1-KHOP-DS-THAT',        1, 'verified',   5, 'Khớp Danh sách trích dẫn thật đã xác nhận',
 'Trùng khớp dấu vân tay với Danh sách trích dẫn thật đã được Moderator xác nhận kèm liên kết bằng chứng hợp lệ (QĐ10).', NULL),
('L2-SAI-LECH-CAU-TRICH',  2, 'conflicted', 1, 'Câu trích sai lệch so với tài liệu nguồn',
 'Câu trích có độ tương đồng thấp hơn ngưỡng quy định (dưới 90% ở chế độ Thông thường hoặc dưới 95% ở chế độ Học thuật nghiêm ngặt); các từ khác biệt được tô sáng (QĐ6, QĐ7).', 'Q02'),
('L2-KHONG-TIM-THAY-NGUON',2, 'conflicted', 1, 'Không tìm thấy câu trích trong tài liệu nguồn',
 'Độ tương đồng tốt nhất với mọi đoạn văn trong tài liệu nguồn tải lên đều dưới 70%; hệ thống hiển thị đoạn gần nhất để đối chiếu.', NULL),
('L2-NGUON-KHONG-DOC-DUOC',2, 'unverified', 3, 'Không có tài liệu nguồn hợp lệ để so khớp',
 'Người dùng chưa tải tài liệu nguồn đối chiếu hoặc tệp nguồn không có lớp văn bản (PDF scan).', NULL),
('L2-KHOP-NGUYEN-VAN',     2, 'verified',   5, 'Khớp nguyên văn 100% với tài liệu nguồn',
 'Câu trích khớp chính xác 100% với văn bản trong tài liệu nguồn tải lên, kèm số trang và đoạn văn cụ thể.', NULL),
('L2-KHOP-GAN-DUNG',       2, 'verified',   4, 'Khớp gần đúng đạt ngưỡng với tài liệu nguồn',
 'Câu trích đạt độ tương đồng từ 90% đến dưới 100% (hoặc >= 95% ở chế độ Nghiêm ngặt); hệ thống vẫn tô sáng các từ/dấu câu khác biệt để người dùng rà lại (QĐ6).', NULL),
('L3-NHAN-DINH-THIEU-NGUON',3,'unverified', 3, 'Nhận định học thuật chưa có nguồn đối chiếu',
 'Nhận định không đi kèm trích dẫn và không có tài liệu nguồn; hệ thống gợi ý tối đa 5 tài liệu liên quan chỉ để tự tham khảo, không phải bằng chứng xác minh (QĐ5).', NULL);

-- 2. Khởi tạo hạn mức mặc định theo vai trò (QĐ1–QĐ3, GĐ-06)
-- Ghi chú: Khách vãng lai (3 lượt/ngày, 5 trích dẫn/lượt theo QĐ1) được lưu tại biến cấu hình + Redis theo IP.
INSERT INTO role_quotas (role, daily_check_limit, max_citations_per_check, max_words_per_check, max_file_size_mb, max_batch_files) VALUES
('student',   10, 50, 10000, 10,  0),
('lecturer',  20, 50, 10000, 10, 30),
('moderator', 20, 50, 10000, 10,  0),
('admin',     20, 50, 10000, 10,  0);
