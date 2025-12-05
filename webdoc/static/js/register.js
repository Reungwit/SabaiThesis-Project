  (function () {
                        function openModal(id) {
                            const m = document.getElementById(id);
                            if (!m) return;
                            m.setAttribute('aria-hidden', 'false');
                            // trap focus แบบง่าย ๆ
                            const btnClose = m.querySelector('[data-close]');
                            btnClose && btnClose.focus();
                            document.body.style.overflow = 'hidden';
                        }
                        function closeModal(el) {
                            const m = el.closest('.modal');
                            if (!m) return;
                            m.setAttribute('aria-hidden', 'true');
                            document.body.style.overflow = '';
                        }
                        document.addEventListener('click', function (e) {
                            const link = e.target.closest('a.open-modal');
                            if (link) {
                                e.preventDefault();
                                const targetId = link.getAttribute('data-modal');
                                if (targetId) openModal(targetId);
                            }
                            const toClose = e.target.closest('[data-close]');
                            if (toClose) { closeModal(toClose); }
                        });
                        // ปิดด้วย ESC
                        document.addEventListener('keydown', function (e) {
                            if (e.key === 'Escape') {
                                document.querySelectorAll('.modal[aria-hidden="false"]').forEach(m => {
                                    m.setAttribute('aria-hidden', 'true');
                                    document.body.style.overflow = '';
                                });
                            }
                        });
                    })();

                    // Form validation and password strength
            document.addEventListener('DOMContentLoaded', function () {
                const form = document.getElementById('registerForm');
                const passwordInput = document.getElementById('id_password1');
                const confirmPasswordInput = document.getElementById('id_password2');
                const passwordStrength = document.getElementById('passwordStrength');
                const submitBtn = document.getElementById('submitBtn');

                // Password strength checker
                passwordInput.addEventListener('input', function () {
                    const password = this.value;
                    const strength = checkPasswordStrength(password);
                    updatePasswordStrength(strength);
                });

                // Confirm password validation
                confirmPasswordInput.addEventListener('input', function () {
                    const password = passwordInput.value;
                    const confirmPassword = this.value;

                    if (confirmPassword && password !== confirmPassword) {
                        this.setCustomValidity('รหัสผ่านไม่ตรงกัน');
                        this.style.borderColor = '#e74c3c';
                    } else {
                        this.setCustomValidity('');
                        this.style.borderColor = '#27ae60';
                    }
                });

                // Form submission
                form.addEventListener('submit', function (e) {
                    submitBtn.classList.add('loading');
                    submitBtn.disabled = true;
                    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> กำลังสมัครสมาชิก...';
                });

                // Password strength function
                function checkPasswordStrength(password) {
                    let score = 0;

                    if (password.length >= 8) score++;
                    if (/[a-z]/.test(password)) score++;
                    if (/[A-Z]/.test(password)) score++;
                    if (/[0-9]/.test(password)) score++;
                    if (/[^A-Za-z0-9]/.test(password)) score++;

                    if (score < 2) return 'weak';
                    if (score < 4) return 'medium';
                    if (score < 5) return 'strong';
                    return 'very-strong';
                }

                // Update password strength indicator
                function updatePasswordStrength(strength) {
                    passwordStrength.className = `password-strength ${strength}`;
                }

                // Add smooth animations to form groups
                const formGroups = document.querySelectorAll('.form-group');
                formGroups.forEach((group, index) => {
                    group.style.animationDelay = `${index * 0.1}s`;
                    group.classList.add('slide-in-left');
                });
            });

            // Add loading state management
            window.addEventListener('beforeunload', function () {
                const submitBtn = document.getElementById('submitBtn');
                if (submitBtn.classList.contains('loading')) {
                    submitBtn.classList.remove('loading');
                    submitBtn.disabled = false;
                    submitBtn.innerHTML = '<i class="fas fa-user-plus"></i> สมัครสมาชิก';
                }
            });