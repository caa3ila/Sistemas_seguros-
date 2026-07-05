package br.edu.universidade.sistema_seguro.controller;

import br.edu.universidade.sistema_seguro.repository.UsuarioRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;


@Controller
public class PainelController {

    @Autowired
    private UsuarioRepository repository;

    @GetMapping("/usuarios/painel")
    public String painel(Model model) {
        model.addAttribute("usuarios", repository.findAll());
        return "painel";
    }
}
