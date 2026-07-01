package com.agriapp.task.repository;

import com.agriapp.task.model.Task;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Timestamp;
import java.time.LocalDate;
import java.time.LocalTime;
import java.util.List;
import java.util.Optional;

@Repository
public class TaskRepository {

    private final JdbcTemplate jdbcTemplate;

    private static final RowMapper<Task> TASK_ROW_MAPPER = new RowMapper<Task>() {
        @Override
        public Task mapRow(ResultSet rs, int rowNum) throws SQLException {
            Task task = new Task();
            task.setId(rs.getString("id"));
            task.setUserId(rs.getString("user_id"));
            task.setFarmId(rs.getString("farm_id"));
            task.setPlotId(rs.getString("plot_id"));
            task.setCropId(rs.getString("crop_id"));
            task.setTitle(rs.getString("title"));
            task.setTaskType(rs.getString("task_type"));
            task.setDescription(rs.getString("description"));

            java.sql.Date planDate = rs.getDate("plan_date");
            if (planDate != null) {
                task.setPlanDate(planDate.toLocalDate());
            }

            java.sql.Time startTime = rs.getTime("start_time");
            if (startTime != null) {
                task.setStartTime(startTime.toLocalTime());
            }

            java.sql.Time endTime = rs.getTime("end_time");
            if (endTime != null) {
                task.setEndTime(endTime.toLocalTime());
            }

            task.setPriority(rs.getString("priority"));
            task.setStatus(rs.getString("status"));

            java.sql.Date actualDate = rs.getDate("actual_date");
            if (actualDate != null) {
                task.setActualDate(actualDate.toLocalDate());
            }

            Timestamp createdAt = rs.getTimestamp("created_at");
            if (createdAt != null) {
                task.setCreatedAt(createdAt.toLocalDateTime());
            }

            Timestamp updatedAt = rs.getTimestamp("updated_at");
            if (updatedAt != null) {
                task.setUpdatedAt(updatedAt.toLocalDateTime());
            }

            task.setDeleted(rs.getInt("deleted"));

            return task;
        }
    };

    public TaskRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    public Optional<Task> findById(String id, String userId) {
        String sql = """
            SELECT id, user_id, farm_id, plot_id, crop_id, title, task_type, description,
                   plan_date, start_time, end_time, priority, status, actual_date,
                   created_at, updated_at, deleted
            FROM agri_task
            WHERE id = ? AND user_id = ? AND deleted = 0
            """;
        List<Task> results = jdbcTemplate.query(sql, TASK_ROW_MAPPER, id, userId);
        return results.isEmpty() ? Optional.empty() : Optional.of(results.get(0));
    }

    public List<Task> findByUserId(String userId) {
        String sql = """
            SELECT id, user_id, farm_id, plot_id, crop_id, title, task_type, description,
                   plan_date, start_time, end_time, priority, status, actual_date,
                   created_at, updated_at, deleted
            FROM agri_task
            WHERE user_id = ? AND deleted = 0
            ORDER BY plan_date ASC, created_at DESC
            """;
        return jdbcTemplate.query(sql, TASK_ROW_MAPPER, userId);
    }

    public List<Task> findByUserIdAndDate(String userId, LocalDate date) {
        String sql = """
            SELECT id, user_id, farm_id, plot_id, crop_id, title, task_type, description,
                   plan_date, start_time, end_time, priority, status, actual_date,
                   created_at, updated_at, deleted
            FROM agri_task
            WHERE user_id = ? AND plan_date = ? AND deleted = 0
            ORDER BY start_time ASC, created_at DESC
            """;
        return jdbcTemplate.query(sql, TASK_ROW_MAPPER, userId, java.sql.Date.valueOf(date));
    }

    public List<Task> findByUserIdAndMonth(String userId, int year, int month) {
        String sql = """
            SELECT id, user_id, farm_id, plot_id, crop_id, title, task_type, description,
                   plan_date, start_time, end_time, priority, status, actual_date,
                   created_at, updated_at, deleted
            FROM agri_task
            WHERE user_id = ? AND YEAR(plan_date) = ? AND MONTH(plan_date) = ? AND deleted = 0
            ORDER BY plan_date ASC, start_time ASC
            """;
        return jdbcTemplate.query(sql, TASK_ROW_MAPPER, userId, year, month);
    }

    public List<Task> findByUserIdAndStatus(String userId, String status) {
        String sql = """
            SELECT id, user_id, farm_id, plot_id, crop_id, title, task_type, description,
                   plan_date, start_time, end_time, priority, status, actual_date,
                   created_at, updated_at, deleted
            FROM agri_task
            WHERE user_id = ? AND status = ? AND deleted = 0
            ORDER BY plan_date ASC, created_at DESC
            """;
        return jdbcTemplate.query(sql, TASK_ROW_MAPPER, userId, status);
    }

    public void save(Task task) {
        String sql = """
            INSERT INTO agri_task (id, user_id, farm_id, plot_id, crop_id, title, task_type,
                                  description, plan_date, start_time, end_time, priority,
                                  status, actual_date, created_at, updated_at, deleted)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """;
        jdbcTemplate.update(sql,
                task.getId(),
                task.getUserId(),
                task.getFarmId(),
                task.getPlotId(),
                task.getCropId(),
                task.getTitle(),
                task.getTaskType(),
                task.getDescription(),
                task.getPlanDate() != null ? java.sql.Date.valueOf(task.getPlanDate()) : null,
                task.getStartTime() != null ? java.sql.Time.valueOf(task.getStartTime()) : null,
                task.getEndTime() != null ? java.sql.Time.valueOf(task.getEndTime()) : null,
                task.getPriority(),
                task.getStatus(),
                task.getActualDate() != null ? java.sql.Date.valueOf(task.getActualDate()) : null,
                task.getCreatedAt() != null ? Timestamp.valueOf(task.getCreatedAt()) : null,
                task.getUpdatedAt() != null ? Timestamp.valueOf(task.getUpdatedAt()) : null,
                task.getDeleted());
    }

    public void update(Task task) {
        String sql = """
            UPDATE agri_task
            SET user_id = ?,
                farm_id = ?,
                plot_id = ?,
                crop_id = ?,
                title = ?,
                task_type = ?,
                description = ?,
                plan_date = ?,
                start_time = ?,
                end_time = ?,
                priority = ?,
                status = ?,
                actual_date = ?,
                updated_at = ?
            WHERE id = ? AND user_id = ? AND deleted = 0
            """;
        jdbcTemplate.update(sql,
                task.getUserId(),
                task.getFarmId(),
                task.getPlotId(),
                task.getCropId(),
                task.getTitle(),
                task.getTaskType(),
                task.getDescription(),
                task.getPlanDate() != null ? java.sql.Date.valueOf(task.getPlanDate()) : null,
                task.getStartTime() != null ? java.sql.Time.valueOf(task.getStartTime()) : null,
                task.getEndTime() != null ? java.sql.Time.valueOf(task.getEndTime()) : null,
                task.getPriority(),
                task.getStatus(),
                task.getActualDate() != null ? java.sql.Date.valueOf(task.getActualDate()) : null,
                task.getUpdatedAt() != null ? Timestamp.valueOf(task.getUpdatedAt()) : null,
                task.getId(),
                task.getUserId());
    }

    public void updateStatus(String id, String userId, String status, LocalDate actualDate) {
        String sql = """
            UPDATE agri_task
            SET status = ?,
                actual_date = ?,
                updated_at = CURRENT_TIMESTAMP(3)
            WHERE id = ? AND user_id = ? AND deleted = 0
            """;
        jdbcTemplate.update(sql,
                status,
                actualDate != null ? java.sql.Date.valueOf(actualDate) : null,
                id,
                userId);
    }

    public void delete(String id, String userId) {
        String sql = """
            UPDATE agri_task
            SET deleted = 1,
                updated_at = CURRENT_TIMESTAMP(3)
            WHERE id = ? AND user_id = ? AND deleted = 0
            """;
        jdbcTemplate.update(sql, id, userId);
    }
}