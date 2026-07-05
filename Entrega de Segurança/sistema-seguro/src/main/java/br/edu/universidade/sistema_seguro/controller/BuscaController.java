package br.edu.universidade.sistema_seguro.controller;

import br.edu.universidade.sistema_seguro.model.Usuario;
import br.edu.universidade.sistema_seguro.repository.UsuarioRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.stream.Collectors;

@RestController
public class BuscaController {

    @Autowired
    private UsuarioRepository repository;

    @GetMapping("/usuarios/busca")
    public List<Usuario> buscarPorNome(@RequestParam String nome) {
        return repository.findByNomeContainingIgnoreCase(nome).stream()
                .peek(u -> u.setSenha(null)) // nunca expor o hash da senha na resposta
                .collect(Collectors.toList());
    }
}
