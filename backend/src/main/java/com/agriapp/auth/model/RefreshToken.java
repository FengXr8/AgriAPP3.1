package com.agriapp.auth.model;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

/**
 * Refresh Token 实体类
 * 对应数据库表 agri_refresh_token
 */
@Data
@NoArgsConstructor
@AllArgsConstructor
public class RefreshToken {

    /** 主键ID */
    private String id;

    /** 用户ID */
    private String userId;

    /** Token 哈希值（SHA-256） */
    private String tokenHash;

    /** 过期时间 */
    private LocalDateTime expiresAt;

    /** 是否已撤销 */
    private boolean revoked;

    /** 创建时间 */
    private LocalDateTime createdAt;
}
