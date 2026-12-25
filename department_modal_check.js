
                    //
                    (function () {
                        function initDepartmentModals() {
                            var formModal = document.getElementById('departmentCreateModal');
                            var deleteModal = document.getElementById('departmentDeleteModal');

                            if (!formModal || !deleteModal) {
                                return;
                            }

                            function openModal(modal) {
                                modal.classList.add('is-open');
                                document.body.classList.add('hr-modal-open');
                            }

                            function closeModal(modal) {
                                modal.classList.remove('is-open');

                                if (!document.querySelector('.hr-modal-overlay.is-open')) {
                                    document.body.classList.remove('hr-modal-open');
                                }
                            }

                            document.addEventListener('click', function (event) {
                                var trigger = event.target.closest('[data-department-modal]');

                                if (trigger) {
                                    var action = trigger.getAttribute('data-department-modal');

                                    if (action === 'create') {
                                        event.preventDefault();
                                        openModal(formModal);
                                    }

                                    if (action === 'delete') {
                                        event.preventDefault();

                                        document.getElementById('departmentDeleteId').value =
                                            trigger.getAttribute('data-record-id') || '';

                                        document.getElementById('departmentDeleteName').textContent =
                                            trigger.getAttribute('data-record-name') || 'this department';

                                        openModal(deleteModal);
                                    }
                                }

                                var closeButton = event.target.closest('[data-department-close]');

                                if (closeButton) {
                                    var target = closeButton.getAttribute('data-department-close');
                                    closeModal(target === 'form' ? formModal : deleteModal);
                                }

                                if (event.target === formModal) {
                                    closeModal(formModal);
                                }

                                if (event.target === deleteModal) {
                                    closeModal(deleteModal);
                                }
                            });

                            document.addEventListener('keydown', function (event) {
                                if (event.key === 'Escape') {
                                    closeModal(formModal);
                                    closeModal(deleteModal);
                                }
                            });

                            var initialModal = formModal.getAttribute('data-initial-modal');

                            if (initialModal === 'create' || initialModal === 'edit') {
                                openModal(formModal);
                            }
                        }

                        if (document.readyState === 'loading') {
                            document.addEventListener('DOMContentLoaded', initDepartmentModals);
                        } else {
                            initDepartmentModals();
                        }
                    })();
                    //
                
