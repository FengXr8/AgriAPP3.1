-- 调整 agri_user 表结构以适配认证需求
-- 调整字段长度、约束、默认值，并更新种子数据的枚举值为大写

-- 1. 更新现有种子数据的 password_hash 为空字符串（为 NOT NULL 约束做准备）
UPDATE agri_user SET password_hash = '' WHERE password_hash IS NULL;

-- 2. 修改 phone 字段：VARCHAR(32) -> VARCHAR(20), NULL -> NOT NULL
ALTER TABLE agri_user MODIFY COLUMN phone VARCHAR(20) NOT NULL COMMENT '手机号，登录凭证';

-- 3. 修改 password_hash 字段：NULL -> NOT NULL
ALTER TABLE agri_user MODIFY COLUMN password_hash VARCHAR(255) NOT NULL COMMENT '密码哈希（BCrypt加密）';

-- 4. 修改 name 字段长度：VARCHAR(64) -> VARCHAR(50)
ALTER TABLE agri_user MODIFY COLUMN name VARCHAR(50) NOT NULL COMMENT '用户昵称';

-- 5. 更新现有数据的 role 值为大写
UPDATE agri_user SET role = UPPER(role) WHERE role != UPPER(role);

-- 6. 修改 role 字段：VARCHAR(32) -> VARCHAR(20), 默认值 'FARMER'
ALTER TABLE agri_user MODIFY COLUMN role VARCHAR(20) NOT NULL DEFAULT 'FARMER' COMMENT '角色：FARMER农户，EXPERT专家，ENTERPRISE企业，ADMIN管理员，SUPER_ADMIN超级管理员';

-- 7. 更新现有数据的 status 值为大写
UPDATE agri_user SET status = UPPER(status) WHERE status != UPPER(status);

-- 8. 修改 status 字段：VARCHAR(32) -> VARCHAR(20), 默认值 'ACTIVE'
ALTER TABLE agri_user MODIFY COLUMN status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE' COMMENT '状态：ACTIVE启用，PENDING待审核，DISABLED禁用，LOCKED锁定，DELETED已删除';
