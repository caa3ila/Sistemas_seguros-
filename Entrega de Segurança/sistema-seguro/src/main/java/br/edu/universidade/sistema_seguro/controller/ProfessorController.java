package br.edu.universidade.sistema_seguro.controller;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class ProfessorController {

    @GetMapping("/professor")
    public String professor() {
        return "Área do PROFESSOR";
    }
}