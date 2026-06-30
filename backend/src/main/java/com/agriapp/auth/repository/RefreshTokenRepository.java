package com.agriapp.auth.repository;

import com.agriapp.auth.model.RefreshToken;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Timestamp;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;

/**
 * Refresh Token 数据访问层
 * 操作 agri_refresh_token 表
 */
@Repository
public class RefreshTokenRepository {

    private final JdbcTemplate jdbcTemplate;

    public RefreshTokenRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    private static final RowMapper<RefreshToken> TOKEN_ROW_MAPPER = new RowMapper<RefreshToken>() {
        @Override
        public RefreshToken mapRow(ResultSet rs, int rowNum) throws SQLException {
            RefreshToken token = new RefreshToken();
            token.setId(rs.getString("id"));
            token.setUserId(rs.getString("user_id"));
            token.setTokenHash(rs.getString("token_hash"));
            token.setRevoked(rs.getBoolean("revoked"));

            Timestamp expiresAt = rs.getTimestamp("expires_at");
            if (expiresAt != null) {
                token.setExpiresAt(expiresAt.toLocalDateTime());
            }

            Timestamp createdAt = rs.getTimestamp("created_at");
            if (createdAt != null) {
                token.setCreatedAt(createdAt.toLocalDateTime());
            }

            return token;
        }
    };

    /**
     * 保存 Refresh Token
     * @param token Refresh Token 对象
     */
    public void save(RefreshToken token) {
        String sql = """
            INSERT INTO agri_refresh_token
                (id, user_id, token_hash, expires_at, revoked, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """;
        jdbcTemplate.update(sql,
                token.getId(),
                token.getUserId(),
                token.getTokenHash(),
                token.getExpiresAt(),
                token.isRevoked(),
                token.getCreatedAt());
    }

    /**
     * 根据 Token 哈希查询
     * @param tokenHash Token 哈希值
     * @return Refresh Token 对象，不存在返回 Optional.empty()
     */
    public Optional<RefreshToken> findByTokenHash(String tokenHash) {
        String sql = """
            SELECT id, user_id, token_hash, expires_at, revoked, created_at
            FROM agri_refresh_token
            WHERE token_hash = ?
            """;
        List<RefreshToken> results = jdbcTemplate.query(sql, TOKEN_ROW_MAPPER, tokenHash);
        return results.isEmpty() ? Optional.empty() : Optional.of(results.get(0));
    }

    /**
     * 撤销指定 Token
     * @param tokenHash Token 哈希值
     */
    public void revoke(String tokenHash) {
        String sql = """
            UPDATE agri_refresh_token
            SET revoked = 1
            WHERE token_hash = ?
            """;
        jdbcTemplate.update(sql, tokenHash);
    }

    /**
     * 撤销用户所有有效 Token
     * @param userId 用户ID
     */
    public void revokeAllByUserId(String userId) {
        String sql = """
            UPDATE agri_refresh_token
            SET revoked = 1
            WHERE user_id = ? AND revoked = 0
            """;
        jdbcTemplate.update(sql, userId);
    }

    /**
     * 删除所有已过期的 Token
     */
    public void deleteExpired() {
        String sql = """
            DELETE FROM agri_refresh_token
            WHERE expires_at < ?
            """;
        jdbcTemplate.update(sql, LocalDateTime.now());
    }
}
