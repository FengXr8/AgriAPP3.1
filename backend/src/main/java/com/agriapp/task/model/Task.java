package com.agriapp.task.model;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class Task {

    private String id;
    private String userId;
    private String farmId;
    private String plotId;
    private String cropId;
    private String title;
    private String taskType;
    private String description;
    private LocalDate planDate;
    private LocalTime startTime;
    private LocalTime endTime;
    private String priority;
    private String status;
    private LocalDate actualDate;
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;
    private Integer deleted;
}