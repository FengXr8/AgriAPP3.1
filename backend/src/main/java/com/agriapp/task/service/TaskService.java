package com.agriapp.task.service;

import com.agriapp.auth.util.CurrentUser;
import com.agriapp.task.dto.TaskCreateRequest;
import com.agriapp.task.dto.TaskDTO;
import com.agriapp.task.dto.TaskMonthlySummaryDTO;
import com.agriapp.task.dto.TaskUpdateRequest;
import com.agriapp.task.model.Task;
import com.agriapp.task.repository.TaskRepository;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.YearMonth;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

@Service
public class TaskService {

    private final TaskRepository taskRepository;
    private final CurrentUser currentUser;

    private static final DateTimeFormatter DATE_FORMATTER = DateTimeFormatter.ofPattern("yyyy-MM-dd");

    public TaskService(TaskRepository taskRepository, CurrentUser currentUser) {
        this.taskRepository = taskRepository;
        this.currentUser = currentUser;
    }

    private String getCurrentUserId() {
        String userId = currentUser.getUserId();
        if (userId == null || userId.isBlank()) {
            throw new IllegalStateException("当前用户未登录");
        }
        return userId;
    }

    private TaskDTO toDTO(Task task) {
        if (task == null) {
            return null;
        }
        TaskDTO dto = new TaskDTO();
        dto.setId(task.getId());
        dto.setUserId(task.getUserId());
        dto.setFarmId(task.getFarmId());
        dto.setPlotId(task.getPlotId());
        dto.setCropId(task.getCropId());
        dto.setTitle(task.getTitle());
        dto.setTaskType(task.getTaskType());
        dto.setDescription(task.getDescription());
        dto.setPlanDate(task.getPlanDate());
        dto.setStartTime(task.getStartTime());
        dto.setEndTime(task.getEndTime());
        dto.setPriority(task.getPriority());
        dto.setStatus(task.getStatus());
        dto.setActualDate(task.getActualDate());
        dto.setCreatedAt(task.getCreatedAt());
        dto.setUpdatedAt(task.getUpdatedAt());
        dto.setDeleted(task.getDeleted());
        return dto;
    }

    private Task toEntity(TaskDTO dto) {
        if (dto == null) {
            return null;
        }
        Task task = new Task();
        task.setId(dto.getId());
        task.setUserId(dto.getUserId());
        task.setFarmId(dto.getFarmId());
        task.setPlotId(dto.getPlotId());
        task.setCropId(dto.getCropId());
        task.setTitle(dto.getTitle());
        task.setTaskType(dto.getTaskType());
        task.setDescription(dto.getDescription());
        task.setPlanDate(dto.getPlanDate());
        task.setStartTime(dto.getStartTime());
        task.setEndTime(dto.getEndTime());
        task.setPriority(dto.getPriority());
        task.setStatus(dto.getStatus());
        task.setActualDate(dto.getActualDate());
        task.setCreatedAt(dto.getCreatedAt());
        task.setUpdatedAt(dto.getUpdatedAt());
        task.setDeleted(dto.getDeleted());
        return task;
    }

    public TaskDTO getTaskById(String id) {
        String userId = getCurrentUserId();
        Optional<Task> task = taskRepository.findById(id, userId);
        return task.map(this::toDTO).orElse(null);
    }

    public List<TaskDTO> getTasksByDate(LocalDate date) {
        String userId = getCurrentUserId();
        List<Task> tasks = taskRepository.findByUserIdAndDate(userId, date);
        return tasks.stream().map(this::toDTO).toList();
    }

    public List<TaskDTO> getTasksByMonth(int year, int month) {
        String userId = getCurrentUserId();
        List<Task> tasks = taskRepository.findByUserIdAndMonth(userId, year, month);
        return tasks.stream().map(this::toDTO).toList();
    }

    public List<TaskDTO> getTasksByStatus(String status) {
        String userId = getCurrentUserId();
        List<Task> tasks = taskRepository.findByUserIdAndStatus(userId, status);
        return tasks.stream().map(this::toDTO).toList();
    }

    public List<TaskDTO> getAllTasks() {
        String userId = getCurrentUserId();
        List<Task> tasks = taskRepository.findByUserId(userId);
        return tasks.stream().map(this::toDTO).toList();
    }

    public List<TaskMonthlySummaryDTO> getMonthlySummary(int year, int month) {
        String userId = getCurrentUserId();
        List<Task> tasks = taskRepository.findByUserIdAndMonth(userId, year, month);

        YearMonth yearMonth = YearMonth.of(year, month);
        int daysInMonth = yearMonth.lengthOfMonth();

        List<TaskMonthlySummaryDTO> summary = new ArrayList<>();

        for (int day = 1; day <= daysInMonth; day++) {
            LocalDate date = LocalDate.of(year, month, day);
            String dateStr = date.format(DATE_FORMATTER);

            int count = (int) tasks.stream()
                    .filter(t -> t.getPlanDate() != null && t.getPlanDate().equals(date))
                    .count();

            TaskMonthlySummaryDTO dto = new TaskMonthlySummaryDTO();
            dto.setDate(dateStr);
            dto.setCount(count);
            dto.setSolarTerm(getSolarTerm(date));

            summary.add(dto);
        }

        return summary;
    }

    private String getSolarTerm(LocalDate date) {
        return null;
    }

    public TaskDTO createTask(TaskCreateRequest request) {
        if (request.getTitle() == null || request.getTitle().trim().isEmpty()) {
            throw new IllegalArgumentException("任务标题不能为空");
        }
        if (request.getTaskType() == null || request.getTaskType().trim().isEmpty()) {
            throw new IllegalArgumentException("任务类型不能为空");
        }
        if (request.getPlanDate() == null) {
            throw new IllegalArgumentException("计划日期不能为空");
        }

        String newId = "task_" + UUID.randomUUID().toString().substring(0, 8);
        String userId = getCurrentUserId();
        LocalDateTime now = LocalDateTime.now();

        Task task = new Task();
        task.setId(newId);
        task.setUserId(userId);
        task.setFarmId(request.getFarmId());
        task.setPlotId(request.getPlotId());
        task.setCropId(request.getCropId());
        task.setTitle(request.getTitle());
        task.setTaskType(request.getTaskType());
        task.setDescription(request.getDescription());
        task.setPlanDate(request.getPlanDate());
        task.setStartTime(request.getStartTime());
        task.setEndTime(request.getEndTime());
        task.setPriority(request.getPriority() != null ? request.getPriority() : "medium");
        task.setStatus("pending");
        task.setActualDate(null);
        task.setCreatedAt(now);
        task.setUpdatedAt(now);
        task.setDeleted(0);

        taskRepository.save(task);

        Optional<Task> saved = taskRepository.findById(newId, userId);
        if (saved.isEmpty()) {
            throw new IllegalStateException("创建任务失败");
        }
        return toDTO(saved.get());
    }

    public TaskDTO updateTask(String id, TaskUpdateRequest request) {
        String userId = getCurrentUserId();
        Optional<Task> existing = taskRepository.findById(id, userId);

        if (existing.isEmpty()) {
            return null;
        }

        Task task = existing.get();

        if (request.getFarmId() != null) {
            task.setFarmId(request.getFarmId());
        }
        if (request.getPlotId() != null) {
            task.setPlotId(request.getPlotId());
        }
        if (request.getCropId() != null) {
            task.setCropId(request.getCropId());
        }
        if (request.getTitle() != null) {
            task.setTitle(request.getTitle());
        }
        if (request.getTaskType() != null) {
            task.setTaskType(request.getTaskType());
        }
        if (request.getDescription() != null) {
            task.setDescription(request.getDescription());
        }
        if (request.getPlanDate() != null) {
            task.setPlanDate(request.getPlanDate());
        }
        if (request.getStartTime() != null) {
            task.setStartTime(request.getStartTime());
        }
        if (request.getEndTime() != null) {
            task.setEndTime(request.getEndTime());
        }
        if (request.getPriority() != null) {
            task.setPriority(request.getPriority());
        }
        if (request.getStatus() != null) {
            task.setStatus(request.getStatus());
        }
        if (request.getActualDate() != null) {
            task.setActualDate(request.getActualDate());
        }

        task.setUpdatedAt(LocalDateTime.now());

        taskRepository.update(task);

        Optional<Task> updated = taskRepository.findById(id, userId);
        return updated.map(this::toDTO).orElse(null);
    }

    public TaskDTO updateTaskStatus(String id, String status) {
        String userId = getCurrentUserId();
        Optional<Task> existing = taskRepository.findById(id, userId);

        if (existing.isEmpty()) {
            return null;
        }

        LocalDate actualDate = "completed".equals(status) ? LocalDate.now() : null;
        taskRepository.updateStatus(id, userId, status, actualDate);

        Optional<Task> updated = taskRepository.findById(id, userId);
        return updated.map(this::toDTO).orElse(null);
    }

    public boolean deleteTask(String id) {
        String userId = getCurrentUserId();
        Optional<Task> existing = taskRepository.findById(id, userId);

        if (existing.isEmpty()) {
            return false;
        }

        taskRepository.delete(id, userId);
        return true;
    }
}