package com.agriapp.task.dto;

import com.fasterxml.jackson.annotation.JsonFormat;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDate;
import java.time.LocalTime;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class TaskUpdateRequest {

    private String farmId;
    private String plotId;
    private String cropId;
    private String title;
    private String taskType;
    private String description;

    @JsonFormat(pattern = "yyyy-MM-dd")
    private LocalDate planDate;

    @JsonFormat(pattern = "HH:mm:ss")
    private LocalTime startTime;

    @JsonFormat(pattern = "HH:mm:ss")
    private LocalTime endTime;

    private String priority;
    private String status;

    @JsonFormat(pattern = "yyyy-MM-dd")
    private LocalDate actualDate;
}