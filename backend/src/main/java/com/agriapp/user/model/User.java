package com.agriapp.user.model;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

/**
 * 用户实体类，对应数据库表 agri_user
 */
@Data
@NoArgsConstructor
@AllArgsConstructor
public class User {

    /** 主键ID */
    private String id;

    /** 手机号，登录凭证 */
    private String phone;

    /** 密码哈希（BCrypt加密） */
    private String passwordHash;

    /** 用户昵称 */
    private String name;

    /** 头像URL */
    private String avatar;

    /** 角色：FARMER/EXPERT/ENTERPRISE/ADMIN/SUPER_ADMIN */
    private UserRole role;

    /** 状态：ACTIVE/PENDING/DISABLED/LOCKED/DELETED */
    private UserStatus status;

    /** 创建时间 */
    private LocalDateTime createdAt;

    /** 更新时间 */
    private LocalDateTime updatedAt;

    /** 软删除标记：0未删除，1已删除 */
    private Integer deleted;
}
