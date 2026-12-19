public class LoginController {

    private final UserRepository repository =
            new UserRepository();

    public boolean login(String username, String password) {
        String storedPassword = repository.findPassword(username);
        return storedPassword.equals(password);
    }
}