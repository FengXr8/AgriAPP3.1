package com.agriapp.task.controller;

import com.agriapp.common.ApiResponse;
import com.agriapp.task.dto.TaskCreateRequest;
import com.agriapp.task.dto.TaskDTO;
import com.agriapp.task.dto.TaskMonthlySummaryDTO;
import com.agriapp.task.dto.TaskUpdateRequest;
import com.agriapp.task.service.TaskService;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDate;
import java.util.List;

@RestController
@RequestMapping("/api/tasks")
public class TaskController {

    private final TaskService taskService;

    public TaskController(TaskService taskService) {
        this.taskService = taskService;
    }

    @GetMapping
    public ApiResponse<List<TaskDTO>> getTasks(
            @RequestParam(required = false) @DateTimeFormat(pattern = "yyyy-MM-dd") LocalDate date,
            @RequestParam(required = false) String status) {
        try {
            List<TaskDTO> tasks;
            if (date != null) {
                tasks = taskService.getTasksByDate(date);
            } else if (status != null && !status.isEmpty()) {
                tasks = taskService.getTasksByStatus(status);
            } else {
                tasks = taskService.getAllTasks();
            }
            return ApiResponse.success(tasks);
        } catch (Exception e) {
            return ApiResponse.error(500, "Internal server error");
        }
    }

    @GetMapping("/monthly")
    public ApiResponse<List<TaskMonthlySummaryDTO>> getMonthlySummary(
            @RequestParam int year,
            @RequestParam int month) {
        try {
            List<TaskMonthlySummaryDTO> summary = taskService.getMonthlySummary(year, month);
            return ApiResponse.success(summary);
        } catch (Exception e) {
            return ApiResponse.error(500, "Internal server error");
        }
    }

    @GetMapping("/{id}")
    public ApiResponse<TaskDTO> getTaskById(@PathVariable String id) {
        try {
            TaskDTO task = taskService.getTaskById(id);
            if (task == null) {
                return ApiResponse.error(404, "Task not found");
            }
            return ApiResponse.success(task);
        } catch (Exception e) {
            return ApiResponse.error(500, "Internal server error");
        }
    }

    @PostMapping
    public ApiResponse<TaskDTO> createTask(@RequestBody TaskCreateRequest request) {
        try {
            TaskDTO created = taskService.createTask(request);
            return ApiResponse.success(created);
        } catch (IllegalArgumentException e) {
            return ApiResponse.error(400, e.getMessage());
        } catch (Exception e) {
            return ApiResponse.error(500, "Internal server error");
        }
    }

    @PutMapping("/{id}")
    public ApiResponse<TaskDTO> updateTask(
            @PathVariable String id,
            @RequestBody TaskUpdateRequest request) {
        try {
            TaskDTO updated = taskService.updateTask(id, request);
            if (updated == null) {
                return ApiResponse.error(404, "Task not found");
            }
            return ApiResponse.success(updated);
        } catch (IllegalArgumentException e) {
            return ApiResponse.error(400, e.getMessage());
        } catch (Exception e) {
            return ApiResponse.error(500, "Internal server error");
        }
    }

    @PatchMapping("/{id}/status")
    public ApiResponse<TaskDTO> updateTaskStatus(
            @PathVariable String id,
            @RequestParam String status) {
        try {
            TaskDTO updated = taskService.updateTaskStatus(id, status);
            if (updated == null) {
                return ApiResponse.error(404, "Task not found");
            }
            return ApiResponse.success(updated);
        } catch (IllegalArgumentException e) {
            return ApiResponse.error(400, e.getMessage());
        } catch (Exception e) {
            return ApiResponse.error(500, "Internal server error");
        }
    }

    @DeleteMapping("/{id}")
    public ApiResponse<Void> deleteTask(@PathVariable String id) {
        try {
            boolean deleted = taskService.deleteTask(id);
            if (!deleted) {
                return ApiResponse.error(404, "Task not found");
            }
            return ApiResponse.success(null);
        } catch (Exception e) {
            return ApiResponse.error(500, "Internal server error");
        }
    }
}