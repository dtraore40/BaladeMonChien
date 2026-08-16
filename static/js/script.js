document.addEventListener('DOMContentLoaded', function() {
    // Gérer l'affichage des messages flash
    const flashMessages = document.querySelectorAll('.alert-flash');
    flashMessages.forEach(function(message) {
        setTimeout(function() {
            message.style.display = 'none';
        }, 5000); // Masquer après 5 secondes
    });

    // Gérer le menu déroulant du profil
    const profileIcon = document.querySelector('.profile-icon-wrapper');
    const profileDropdown = document.querySelector('.profile-dropdown');

    if (profileIcon && profileDropdown) {
        profileIcon.addEventListener('click', function() {
            profileDropdown.classList.toggle('show');
        });

        // Cacher le menu déroulant si l'utilisateur clique en dehors
        window.addEventListener('click', function(event) {
            if (!profileIcon.contains(event.target) && !profileDropdown.contains(event.target)) {
                profileDropdown.classList.remove('show');
            }
        });
    }
});

