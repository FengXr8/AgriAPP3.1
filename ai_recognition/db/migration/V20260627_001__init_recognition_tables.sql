-- ============================================================================
-- AgriApp 2.1 - 病虫害识别模块数据库脚本
-- Flyway 命名规范：V{version}__{description}.sql
-- ============================================================================
-- 版本: V1
-- 说明: 初始化病虫害识别相关表（agri_ 开头）
-- 注意: 不修改核心公共表 agri_user, agri_farm, agri_field_plot, agri_crop
-- ============================================================================

-- ---------------------------------------------------------------------------
-- 表1: agri_recognition_result - 识别结果表
-- 对齐《AgriApp2.1-字段清单.md》第七章 7.3.1
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `agri_recognition_result` (
    `id` VARCHAR(64) NOT NULL COMMENT '主键ID',
    `user_id` VARCHAR(64) NULL COMMENT '用户ID（外键，关联agri_user）',
    `image_url` VARCHAR(500) NOT NULL COMMENT '图片URL',
    `image_hash` VARCHAR(64) NULL COMMENT '图片MD5哈希（去重）',
    `crop_type` VARCHAR(100) NOT NULL COMMENT '作物类型',
    `disease_name` VARCHAR(100) NOT NULL COMMENT '病虫害名称',
    `disease_id` INT NULL COMMENT '病害类别ID（0-37）',
    `confidence` DECIMAL(5,4) NOT NULL COMMENT '置信度（0.0000-1.0000）',
    `danger_level` VARCHAR(32) NOT NULL DEFAULT 'moderate' COMMENT '危险等级：critical/high/moderate/low',
    `status` VARCHAR(32) NOT NULL DEFAULT 'pending' COMMENT '状态：pending/processing/completed',
    `description` TEXT NULL COMMENT '病害描述',
    `symptoms_json` TEXT NULL COMMENT '症状列表（JSON数组）',
    `created_at` DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间',
    `updated_at` DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间',
    `deleted` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '软删除标记：0-未删除，1-已删除',
    PRIMARY KEY (`id`),
    INDEX `idx_user_id` (`user_id`),
    INDEX `idx_disease_name` (`disease_name`),
    INDEX `idx_status` (`status`),
    INDEX `idx_created_at` (`created_at`),
    CONSTRAINT `fk_recognition_user` FOREIGN KEY (`user_id`) REFERENCES `agri_user` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='识别结果表';


-- ---------------------------------------------------------------------------
-- 表2: agri_recognition_detection - 识别检测框表
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `agri_recognition_detection` (
    `id` VARCHAR(64) NOT NULL COMMENT '主键ID',
    `recognition_id` VARCHAR(64) NOT NULL COMMENT '识别结果ID（外键）',
    `x1` DECIMAL(10,2) NOT NULL COMMENT '边界框左上角X坐标',
    `y1` DECIMAL(10,2) NOT NULL COMMENT '边界框左上角Y坐标',
    `x2` DECIMAL(10,2) NOT NULL COMMENT '边界框右下角X坐标',
    `y2` DECIMAL(10,2) NOT NULL COMMENT '边界框右下角Y坐标',
    `confidence` DECIMAL(5,4) NOT NULL COMMENT '检测置信度',
    `created_at` DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间',
    `deleted` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '软删除标记',
    PRIMARY KEY (`id`),
    INDEX `idx_recognition_id` (`recognition_id`),
    CONSTRAINT `fk_detection_recognition` FOREIGN KEY (`recognition_id`) REFERENCES `agri_recognition_result` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='识别检测框表';


-- ---------------------------------------------------------------------------
-- 表3: agri_disease_info - 病虫害信息表
-- 对齐《AgriApp2.1-字段清单.md》第八章
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `agri_disease_info` (
    `id` INT NOT NULL COMMENT '病害类别ID（0-37）',
    `disease_code` VARCHAR(64) NOT NULL COMMENT '病害英文代码',
    `disease_name` VARCHAR(100) NOT NULL COMMENT '病害中文名称',
    `crop_type` VARCHAR(100) NOT NULL COMMENT '作物类型',
    `description` TEXT NULL COMMENT '病害症状描述',
    `danger_level` VARCHAR(32) NULL COMMENT '危险等级：critical/high/moderate/low',
    `created_at` DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间',
    `updated_at` DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间',
    `deleted` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '软删除标记',
    PRIMARY KEY (`id`),
    UNIQUE INDEX `idx_disease_code` (`disease_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='病虫害信息表';


-- ---------------------------------------------------------------------------
-- 表4: agri_control_suggestion - 防治建议表
-- 对齐《AgriApp2.1-字段清单.md》第七章 7.3.2
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `agri_control_suggestion` (
    `id` VARCHAR(64) NOT NULL COMMENT '主键ID',
    `disease_id` INT NOT NULL COMMENT '病害ID（外键，关联agri_disease_info）',
    `recognition_id` VARCHAR(64) NULL COMMENT '识别结果ID（可选）',
    `prevention_methods_json` TEXT NULL COMMENT '预防方法（JSON数组）',
    `chemical_controls_json` TEXT NULL COMMENT '化学防治方法（JSON数组）',
    `biological_controls_json` TEXT NULL COMMENT '生物防治方法（JSON数组）',
    `precautions` TEXT NULL COMMENT '注意事项',
    `created_at` DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间',
    `updated_at` DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3) COMMENT '更新时间',
    `deleted` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '软删除标记',
    PRIMARY KEY (`id`),
    INDEX `idx_disease_id` (`disease_id`),
    INDEX `idx_recognition_id` (`recognition_id`),
    CONSTRAINT `fk_suggestion_disease` FOREIGN KEY (`disease_id`) REFERENCES `agri_disease_info` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='防治建议表';


-- ---------------------------------------------------------------------------
-- 表5: agri_recognition_feedback - 识别反馈表
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `agri_recognition_feedback` (
    `id` VARCHAR(64) NOT NULL COMMENT '主键ID',
    `recognition_id` VARCHAR(64) NOT NULL COMMENT '识别结果ID（外键）',
    `user_id` VARCHAR(64) NULL COMMENT '用户ID',
    `is_correct` TINYINT(1) NULL COMMENT '识别结果是否正确',
    `actual_disease_id` INT NULL COMMENT '用户实际选择的病害ID',
    `comment` TEXT NULL COMMENT '用户评价内容',
    `rating` TINYINT(1) NULL COMMENT '星级评分（1-5）',
    `created_at` DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '创建时间',
    `deleted` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '软删除标记',
    PRIMARY KEY (`id`),
    INDEX `idx_recognition_id` (`recognition_id`),
    INDEX `idx_user_id` (`user_id`),
    CONSTRAINT `fk_feedback_recognition` FOREIGN KEY (`recognition_id`) REFERENCES `agri_recognition_result` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='识别反馈表';


-- ---------------------------------------------------------------------------
-- 初始化38类病虫害数据
-- ---------------------------------------------------------------------------
INSERT INTO `agri_disease_info` (`id`, `disease_code`, `disease_name`, `crop_type`, `description`, `danger_level`) VALUES
(0, 'pumpkin_powdery_mildew', '南瓜白粉病', '南瓜', '叶片表面出现白色粉状物，后期变成灰白色', 'medium'),
(1, 'potato_healthy', '土豆健康叶片', '土豆', '叶片颜色正常，无病斑虫害，生长健壮', 'low'),
(2, 'soybean_healthy', '大豆健康叶片', '大豆', '叶片颜色正常，无病斑虫害，生长健壮', 'low'),
(3, 'citrus_greening', '柑橘黄龙病', '柑橘', '叶片斑驳黄化，果实畸形青果，无法治愈', 'high'),
(4, 'raspberry_healthy', '树莓健康叶片', '树莓', '叶片颜色正常，无病斑虫害，生长健壮', 'low'),
(5, 'peach_healthy', '桃子健康叶片', '桃子', '叶片颜色正常，无病斑虫害，生长健壮', 'low'),
(6, 'peach_bacterial_shot_hole', '桃树细菌性穿孔病', '桃树', '叶片出现水渍状小斑点，后期穿孔', 'medium'),
(7, 'cherry_healthy', '樱桃健康叶片', '樱桃', '叶片颜色正常，无病斑虫害，生长健壮', 'low'),
(8, 'cherry_powdery_mildew', '樱桃白粉病', '樱桃', '叶片表面出现白色粉状物，后期叶片卷曲', 'medium'),
(9, 'corn_healthy', '玉米健康叶片', '玉米', '叶片颜色正常，无病斑虫害，生长健壮', 'low'),
(10, 'corn_northern_leaf_blight', '玉米大斑病', '玉米', '叶片出现长梭形灰褐色病斑', 'medium'),
(11, 'corn_gray_leaf_spot', '玉米灰斑病', '玉米', '叶片出现灰色至灰褐色椭圆形病斑', 'medium'),
(12, 'corn_rust', '玉米锈病', '玉米', '叶片出现橙黄色锈斑，病斑隆起呈疱疹状', 'high'),
(13, 'bell_pepper_healthy', '甜椒健康叶片', '甜椒', '叶片颜色正常，无病斑虫害，生长健壮', 'low'),
(14, 'bell_pepper_bacterial_spot', '甜椒细菌性斑点病', '甜椒', '叶片出现水渍状小斑点，后期变成褐色', 'medium'),
(15, 'tomato_healthy', '番茄健康叶片', '番茄', '叶片颜色正常，无病斑虫害，生长健壮', 'low'),
(16, 'tomato_leaf_mold', '番茄叶霉病', '番茄', '叶片正面出现黄绿色斑块，背面有灰褐色霉层', 'high'),
(17, 'tomato_leaf_spot', '番茄斑枯病', '番茄', '叶片出现灰白色小斑点，边缘褐色', 'medium'),
(18, 'tomato_early_blight', '番茄早疫病', '番茄', '叶片出现暗褐色同心轮纹斑', 'medium'),
(19, 'tomato_late_blight', '番茄晚疫病', '番茄', '叶片出现水渍状暗褐色斑，迅速扩展', 'high'),
(20, 'tomato_spider_mite', '番茄红蜘蛛虫害', '番茄', '叶片正面出现黄白色小点，严重时叶片变白', 'medium'),
(21, 'tomato_bacterial_spot', '番茄细菌性斑点病', '番茄', '叶片出现水渍状小斑点，周围有黄色晕圈', 'medium'),
(22, 'tomato_mosaic_virus', '番茄花叶病毒病', '番茄', '叶片出现黄绿相间斑纹，叶片皱缩畸形', 'high'),
(23, 'tomato_target_spot', '番茄轮纹斑病', '番茄', '叶片出现暗褐色同心轮纹斑', 'medium'),
(24, 'tomato_tylcv', '番茄黄化曲叶病毒', '番茄', '叶片边缘黄化，叶缘向上卷曲，植株矮化', 'high'),
(25, 'apple_healthy', '苹果健康叶片', '苹果', '叶片颜色正常，无病斑虫害，生长健壮', 'low'),
(26, 'apple_Alternaria_leaf_spot', '苹果斑点落叶病', '苹果', '叶片出现褐色至暗褐色圆形病斑', 'medium'),
(27, 'apple_rust', '苹果锈病', '苹果', '叶片出现橙黄色锈斑，严重时叶片枯死', 'medium'),
(28, 'apple_bitter_rot', '苹果黑腐病', '苹果', '叶片出现褐色病斑，后期变黑腐烂', 'high'),
(29, 'strawberry_healthy', '草莓健康叶片', '草莓', '叶片颜色正常，无病斑虫害，生长健壮', 'low'),
(30, 'strawberry_leaf_scorch', '草莓叶焦病', '草莓', '叶片边缘出现褐色焦枯斑', 'medium'),
(31, 'grape_healthy', '葡萄健康叶片', '葡萄', '叶片颜色正常，无病斑虫害，生长健壮', 'low'),
(32, 'grape_downy_mildew', '葡萄霜霉病', '葡萄', '叶片出现黄色病斑，背面有白色霜霉层', 'high'),
(33, 'grape_black_pox', '葡萄黑痘病', '葡萄', '叶片出现褐色病斑，边缘暗褐色', 'medium'),
(34, 'grape_black_rot', '葡萄黑麻疹病', '葡萄', '叶片出现灰褐色小斑点，后期变黑', 'medium'),
(35, 'blueberry_healthy', '蓝莓健康叶片', '蓝莓', '叶片颜色正常，无病斑虫害，生长健壮', 'low'),
(36, 'potato_early_blight', '马铃薯早疫病', '马铃薯', '叶片出现暗褐色同心轮纹斑', 'medium'),
(37, 'potato_late_blight', '马铃薯晚疫病', '马铃薯', '叶片出现水渍状暗褐色斑，迅速扩展腐烂', 'high');
