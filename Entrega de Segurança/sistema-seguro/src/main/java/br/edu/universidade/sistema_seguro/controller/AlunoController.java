package br.edu.universidade.sistema_seguro.controller;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class AlunoController {

    @GetMapping("/aluno")
    public String aluno() {
        return "Área do ALUNO";
    }
}