package br.edu.universidade.sistema_seguro.controller;

import br.edu.universidade.sistema_seguro.model.Role;
import br.edu.universidade.sistema_seguro.model.Usuario;
import br.edu.universidade.sistema_seguro.repository.UsuarioRepository;
import jakarta.validation.Valid;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.stream.Collectors;

@RestController
@RequestMapping("/usuarios")
public class UsuarioController {

    @Autowired
    private UsuarioRepository repository;
    @Autowired
    private PasswordEncoder encoder;

    @GetMapping
    public List<Usuario> listar() {
        return repository.findAll().stream()
                .peek(u -> u.setSenha(null))
                .collect(Collectors.toList());
    }


    @PostMapping
    public Usuario cadastrar(@Valid @RequestBody Usuario usuario) {

        usuario.setId(null);
        usuario.setRole(Role.ALUNO);
        usuario.setSenha(
                encoder.encode(usuario.getSenha())
        );

        Usuario salvo = repository.save(usuario);
        salvo.setSenha(null);
        return salvo;
    }
}