package com.agriapp.user.repository;

import com.agriapp.user.model.User;
import com.agriapp.user.model.UserRole;
import com.agriapp.user.model.UserStatus;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Timestamp;
import java.util.List;
import java.util.Optional;

/**
 * 用户数据访问层，操作 agri_user 表
 */
@Repository
public class UserRepository {

    private final JdbcTemplate jdbcTemplate;

    public UserRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    private static final RowMapper<User> USER_ROW_MAPPER = new RowMapper<User>() {
        @Override
        public User mapRow(ResultSet rs, int rowNum) throws SQLException {
            User user = new User();
            user.setId(rs.getString("id"));
            user.setPhone(rs.getString("phone"));
            user.setPasswordHash(rs.getString("password_hash"));
            user.setName(rs.getString("name"));
            user.setAvatar(rs.getString("avatar"));

            String roleValue = rs.getString("role");
            if (roleValue != null) {
                user.setRole(UserRole.fromValue(roleValue));
            }

            String statusValue = rs.getString("status");
            if (statusValue != null) {
                user.setStatus(UserStatus.fromValue(statusValue));
            }

            Timestamp createdAt = rs.getTimestamp("created_at");
            if (createdAt != null) {
                user.setCreatedAt(createdAt.toLocalDateTime());
            }

            Timestamp updatedAt = rs.getTimestamp("updated_at");
            if (updatedAt != null) {
                user.setUpdatedAt(updatedAt.toLocalDateTime());
            }

            user.setDeleted(rs.getInt("deleted"));

            return user;
        }
    };

    /**
     * 根据 ID 查询用户
     * @param id 用户ID
     * @return 用户对象，不存在返回 Optional.empty()
     */
    public Optional<User> findById(String id) {
        String sql = """
            SELECT id, phone, password_hash, name, avatar, role, status,
                   created_at, updated_at, deleted
            FROM agri_user
            WHERE id = ? AND deleted = 0
            """;
        List<User> results = jdbcTemplate.query(sql, USER_ROW_MAPPER, id);
        return results.isEmpty() ? Optional.empty() : Optional.of(results.get(0));
    }

    /**
     * 根据手机号查询用户
     * @param phone 手机号
     * @return 用户对象，不存在返回 Optional.empty()
     */
    public Optional<User> findByPhone(String phone) {
        String sql = """
            SELECT id, phone, password_hash, name, avatar, role, status,
                   created_at, updated_at, deleted
            FROM agri_user
            WHERE phone = ? AND deleted = 0
            """;
        List<User> results = jdbcTemplate.query(sql, USER_ROW_MAPPER, phone);
        return results.isEmpty() ? Optional.empty() : Optional.of(results.get(0));
    }

    /**
     * 检查手机号是否已存在
     * @param phone 手机号
     * @return true 表示已存在
     */
    public boolean existsByPhone(String phone) {
        String sql = """
            SELECT COUNT(*)
            FROM agri_user
            WHERE phone = ? AND deleted = 0
            """;
        Integer count = jdbcTemplate.queryForObject(sql, Integer.class, phone);
        return count != null && count > 0;
    }

    /**
     * 保存新用户
     * @param user 用户对象
     */
    public void save(User user) {
        String sql = """
            INSERT INTO agri_user
                (id, phone, password_hash, name, avatar, role, status,
                 created_at, updated_at, deleted)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """;
        jdbcTemplate.update(sql,
                user.getId(),
                user.getPhone(),
                user.getPasswordHash(),
                user.getName(),
                user.getAvatar(),
                user.getRole() != null ? user.getRole().getValue() : null,
                user.getStatus() != null ? user.getStatus().getValue() : null,
                user.getCreatedAt(),
                user.getUpdatedAt(),
                user.getDeleted());
    }

    /**
     * 更新用户信息
     * @param user 用户对象
     */
    public void update(User user) {
        String sql = """
            UPDATE agri_user
            SET phone = ?,
                password_hash = ?,
                name = ?,
                avatar = ?,
                role = ?,
                status = ?,
                updated_at = ?
            WHERE id = ?
            """;
        jdbcTemplate.update(sql,
                user.getPhone(),
                user.getPasswordHash(),
                user.getName(),
                user.getAvatar(),
                user.getRole() != null ? user.getRole().getValue() : null,
                user.getStatus() != null ? user.getStatus().getValue() : null,
                user.getUpdatedAt(),
                user.getId());
    }

    /**
     * 更新用户密码
     * @param id 用户ID
     * @param passwordHash 新的密码哈希
     */
    public void updatePassword(String id, String passwordHash) {
        String sql = """
            UPDATE agri_user
            SET password_hash = ?,
                updated_at = ?
            WHERE id = ?
            """;
        jdbcTemplate.update(sql, passwordHash, java.time.LocalDateTime.now(), id);
    }

    /**
     * 软删除用户
     * @param id 用户ID
     */
    public void softDelete(String id) {
        String sql = """
            UPDATE agri_user
            SET deleted = 1,
                updated_at = ?
            WHERE id = ?
            """;
        jdbcTemplate.update(sql, java.time.LocalDateTime.now(), id);
    }
}
