-- 直接创建表，不需要 USE

-- 1. 识别结果表
CREATE TABLE IF NOT EXISTS agri_recognition_result (
  id VARCHAR(64) PRIMARY KEY COMMENT '主键ID',
  user_id VARCHAR(64) NULL COMMENT '用户ID',
  image_url VARCHAR(500) COMMENT '图片URL',
  crop_type VARCHAR(100) NOT NULL COMMENT '作物类型',
  disease_name VARCHAR(100) NOT NULL COMMENT '病虫害名称',
  disease_id INT COMMENT '病害类别ID',
  confidence DECIMAL(5,4) NOT NULL COMMENT '置信度',
  danger_level VARCHAR(32) DEFAULT 'moderate' COMMENT '危险等级：critical/high/moderate/low',
  status VARCHAR(32) DEFAULT 'completed' COMMENT '状态：pending/processing/completed',
  description TEXT COMMENT '病害描述',
  symptoms_json TEXT COMMENT '症状列表JSON',
  suggestion_json TEXT COMMENT '防治建议JSON',
  created_at DATETIME(3) DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间',
  updated_at DATETIME(3) DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间',
  deleted TINYINT(1) DEFAULT 0 COMMENT '软删除标记：0未删除，1已删除',
  INDEX idx_recognition_user_id (user_id),
  INDEX idx_recognition_created_at (created_at),
  INDEX idx_recognition_user_deleted_created_at (user_id, deleted, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='识别结果表';

-- 2. 病虫害信息表（38种病害）
CREATE TABLE IF NOT EXISTS agri_disease_info (
  id INT PRIMARY KEY COMMENT '病害类别ID(0-37)',
  disease_code VARCHAR(64) NOT NULL COMMENT '病害英文代码',
  disease_name VARCHAR(100) NOT NULL COMMENT '病害中文名称',
  crop_type VARCHAR(100) NOT NULL COMMENT '作物类型',
  description TEXT COMMENT '病害症状描述',
  danger_level VARCHAR(32) COMMENT '危险等级：critical/high/moderate/low',
  created_at DATETIME(3) DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间',
  updated_at DATETIME(3) DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间',
  deleted TINYINT(1) DEFAULT 0 COMMENT '软删除标记：0未删除，1已删除',
  UNIQUE INDEX idx_disease_code (disease_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='病虫害信息表';

-- 3. 防治建议表
CREATE TABLE IF NOT EXISTS agri_control_suggestion (
  id VARCHAR(64) PRIMARY KEY COMMENT '主键ID',
  disease_id INT NOT NULL COMMENT '病害ID',
  recognition_id VARCHAR(64) COMMENT '识别结果ID',
  prevention_methods_json TEXT COMMENT '预防方法JSON',
  chemical_controls_json TEXT COMMENT '化学防治JSON',
  biological_controls_json TEXT COMMENT '生物防治JSON',
  precautions TEXT COMMENT '注意事项',
  created_at DATETIME(3) DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间',
  updated_at DATETIME(3) DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间',
  deleted TINYINT(1) DEFAULT 0 COMMENT '软删除标记：0未删除，1已删除',
  INDEX idx_suggestion_disease_id (disease_id),
  INDEX idx_suggestion_recognition_id (recognition_id),
  INDEX idx_suggestion_disease_deleted (disease_id, deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='防治建议表';

-- 4. 检测框表（可选，用于目标检测）
CREATE TABLE IF NOT EXISTS agri_recognition_detection (
  id VARCHAR(64) PRIMARY KEY COMMENT '主键ID',
  recognition_id VARCHAR(64) NOT NULL COMMENT '识别结果ID',
  x1 DECIMAL(10,2) COMMENT '左上X坐标',
  y1 DECIMAL(10,2) COMMENT '左上Y坐标',
  x2 DECIMAL(10,2) COMMENT '右下X坐标',
  y2 DECIMAL(10,2) COMMENT '右下Y坐标',
  confidence DECIMAL(5,4) COMMENT '检测置信度',
  created_at DATETIME(3) DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间',
  deleted TINYINT(1) DEFAULT 0 COMMENT '软删除标记：0未删除，1已删除',
  INDEX idx_detection_recognition_id (recognition_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='检测框表';