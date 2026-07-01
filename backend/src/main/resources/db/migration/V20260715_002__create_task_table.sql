CREATE TABLE IF NOT EXISTS agri_task (
    id VARCHAR(64) NOT NULL COMMENT '主键ID',
    user_id VARCHAR(64) NOT NULL COMMENT '所属用户ID',
    farm_id VARCHAR(64) NULL COMMENT '所属农场ID',
    plot_id VARCHAR(64) NULL COMMENT '所属地块ID',
    crop_id VARCHAR(64) NULL COMMENT '关联作物ID',
    title VARCHAR(100) NOT NULL COMMENT '任务标题',
    task_type VARCHAR(32) NOT NULL COMMENT '任务类型：sowing/fertilize/irrigate/harvest/spray/prune/other',
    description TEXT NULL COMMENT '任务描述',
    plan_date DATE NOT NULL COMMENT '计划日期',
    start_time TIME NULL COMMENT '开始时间',
    end_time TIME NULL COMMENT '结束时间',
    priority VARCHAR(16) NOT NULL DEFAULT 'medium' COMMENT '优先级：high/medium/low',
    status VARCHAR(16) NOT NULL DEFAULT 'pending' COMMENT '状态：pending/in_progress/completed/cancelled',
    actual_date DATE NULL COMMENT '实际完成日期',
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间',
    updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间',
    deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '软删除标记',
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='农事任务表';

CREATE INDEX IF NOT EXISTS idx_user_id ON agri_task(user_id);
CREATE INDEX IF NOT EXISTS idx_user_plan_date ON agri_task(user_id, plan_date, deleted);
CREATE INDEX IF NOT EXISTS idx_user_status ON agri_task(user_id, status, deleted);