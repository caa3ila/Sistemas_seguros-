package br.edu.universidade.sistema_seguro.repository;

import br.edu.universidade.sistema_seguro.model.Usuario;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface UsuarioRepository extends JpaRepository<Usuario, Long> {

    Optional<Usuario> findByEmail(String email);


    List<Usuario> findByNomeContainingIgnoreCase(String nome);

}