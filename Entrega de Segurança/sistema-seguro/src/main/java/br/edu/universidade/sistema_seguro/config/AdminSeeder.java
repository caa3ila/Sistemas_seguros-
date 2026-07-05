package br.edu.universidade.sistema_seguro.config;

import br.edu.universidade.sistema_seguro.model.Role;
import br.edu.universidade.sistema_seguro.model.Usuario;
import br.edu.universidade.sistema_seguro.repository.UsuarioRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.CommandLineRunner;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Component;

@Component
public class AdminSeeder implements CommandLineRunner {

    @Autowired
    private UsuarioRepository repository;

    @Autowired
    private PasswordEncoder encoder;

    @Value("${ADMIN_EMAIL:admin@sistema-seguro.local}")
    private String adminEmail;

    @Value("${ADMIN_SENHA:senha123}")
    private String adminSenha;

    @Override
    public void run(String... args) {
        boolean existeAdmin = repository.findByEmail(adminEmail).isPresent();
        if (!existeAdmin) {
            Usuario admin = new Usuario();
            admin.setNome("Administrador");
            admin.setEmail(adminEmail);
            admin.setSenha(encoder.encode(adminSenha));
            admin.setRole(Role.ADMIN);
            repository.save(admin);
        }
    }
}
