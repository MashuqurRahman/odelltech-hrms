(function($) {
    'use strict';




    // ============================================
    // DOCUMENT READY
    // ============================================
    $(document).ready(function() {
        initSidebar();
    });

    // ============================================
    // SIDEBAR FUNCTIONALITY
    // ============================================
    function initSidebar() {
        const $sidebar = $('#sidebar');
        const $overlay = $('#overlay');
        const $openBtn = $('#openSidebar');
        const $closeBtn = $('#closeSidebar');

        // Open sidebar
        $openBtn.on('click', function() {
            $sidebar.addClass('active');
            $overlay.addClass('active');
            $('body').css('overflow', 'hidden');
        });

        // Close sidebar
        function closeSidebar() {
            $sidebar.removeClass('active');
            $overlay.removeClass('active');
            $('body').css('overflow', '');
        }

        $closeBtn.on('click', closeSidebar);
        $overlay.on('click', closeSidebar);

        // Close sidebar on escape key
        $(document).on('keydown', function(e) {
            if (e.key === 'Escape' && $sidebar.hasClass('active')) {
                closeSidebar();
            }
        });

        // Handle window resize
        let resizeTimer;
        $(window).on('resize', function() {
            clearTimeout(resizeTimer);
            resizeTimer = setTimeout(function() {
                if ($(window).width() > 1199) {
                    closeSidebar();
                }
            }, 250);
        });

        // Navigation link click
        $('.nav-link').on('click', function() {
            // Update active state
            $('.nav-item').removeClass('active');
            $(this).closest('.nav-item').addClass('active');

        });

        //submenu
        $('.sidebar-nav > ul > li > a').on('click', function(e) {
            e.stopPropagation();
            $('.sidebar-nav .nav-submenu').slideUp();
            $(this).next().is(":visible") || $(this).next().slideDown();
        });

        $('.nav-submenu > li > a').on('click', function(e) {
            e.stopPropagation();
            $('.nav-submenu ul').slideUp();
            $(this).next().is(":visible") || $(this).next().slideDown();
        });


    }





    // User profile employee form interactions and repeaters
    // ==========================================
    //  PHOTO UPLOAD PREVIEW
    // ==========================================
    $('#photoInput').on('change', function(e) {
        var file = e.target.files[0];
        if (file && file.type.startsWith('image/')) {
            var reader = new FileReader();
            reader.onload = function(ev) {
                $('#previewImg').attr('src', ev.target.result).attr('alt', 'Uploaded employee photo');
            };
            reader.readAsDataURL(file);
        }
    });

    // ==========================================
    //  REPEATER — ADD MORE (Education)
    // ==========================================
    $('#addEducation').on('click', function() {
        var $container = $('#educationContainer');
        var $template = $container.find('.repeater-block').first().clone();
        cleanRepeaterBlock($template);
        addRemoveButton($template);
        $template.addClass('new-block');
        $container.append($template);
        scrollToElement($template);
    });

    // ==========================================
    //  REPEATER — ADD MORE (Certifications)
    // ==========================================
    $('#addCertification').on('click', function() {
        var $container = $('#certificationContainer');
        var $template = $container.find('.repeater-block').first().clone();
        cleanRepeaterBlock($template);
        addRemoveButton($template);
        $template.addClass('new-block');
        $container.append($template);
        scrollToElement($template);
    });

    // ==========================================
    //  REPEATER — ADD MORE (Experience)
    // ==========================================
    $('#addExperience').on('click', function() {
        var $container = $('#experienceContainer');
        var $template = $container.find('.repeater-block').first().clone();
        cleanRepeaterBlock($template);
        addRemoveButton($template);
        $template.addClass('new-block');
        $container.append($template);
        scrollToElement($template);
    });

    // ==========================================
    //  REPEATER — ADD MORE (Attendance Device)
    // ==========================================
    $('#addAttendance').on('click', function() {
        var $container = $('#attendanceContainer');
        var $template = $container.find('.repeater-block').first().clone();
        cleanRepeaterBlock($template);
        addRemoveButton($template);
        $template.addClass('new-block');
        $container.append($template);
        scrollToElement($template);
    });

    // ==========================================
    //  REPEATER HELPERS
    // ==========================================
    function cleanRepeaterBlock($block) {
        $block.find('input[type="text"], input[type="email"], input[type="tel"], input[type="date"]').val('');
        $block.find('select').prop('selectedIndex', 0);
        $block.find('input[type="file"]').val('');
        $block.removeClass('new-block');
    }

    function addRemoveButton($block) {
        if ($block.find('.btn-remove-block').length === 0) {
            var $btn = $('<button>', {
                type: 'button',
                class: 'btn-remove-block',
                'aria-label': 'Remove this entry',
                html: '<i class="bi bi-x"></i>'
            });
            $btn.on('click', function() {
                var $parent = $(this).closest('.repeater-block');
                $parent.css({
                    opacity: 0,
                    transform: 'translateY(-10px)',
                    maxHeight: 0,
                    overflow: 'hidden',
                    paddingTop: 0,
                    paddingBottom: 0,
                    marginBottom: 0
                });
                setTimeout(function() {
                    $parent.remove();
                }, 350);
            });
            $block.prepend($btn);
        }
    }

    function scrollToElement($el) {
        setTimeout(function() {
            $('html, body').animate({
                scrollTop: $el.offset().top - 100
            }, 400);
        }, 100);
    }

    // ==========================================
    //  REMOVE BLOCK (Delegated)
    // ==========================================
    $(document).on('click', '.btn-remove-block', function() {
        var $block = $(this).closest('.repeater-block');
        var $container = $block.parent();

        // Prevent removing last block
        if ($container.find('.repeater-block').length <= 1) {
            alert('At least one entry is required.');
            return;
        }

        $block.css({
            transition: 'all .3s ease',
            opacity: 0,
            transform: 'translateY(-10px)',
            maxHeight: 0,
            overflow: 'hidden',
            paddingTop: 0,
            paddingBottom: 0,
            marginTop: 0,
            marginBottom: 0,
            borderWidth: 0
        });

        setTimeout(function() {
            $block.remove();
        }, 350);
    });

    // ==========================================
    //  FILE UPLOAD HANDLERS
    // ==========================================
    $(document).on('change', '.btn-upload-cert input[type="file"], .btn-upload-doc input[type="file"]', function() {
        var file = this.files[0];
        if (!file) return;

        var $row = $(this).closest('.row');
        var $fileDisplay = $row.find('.file-display');

        if ($fileDisplay.length) {
            var fileName = file.name;
            var fileSize = (file.size / (1024 * 1024)).toFixed(1) + 'MB';
            $fileDisplay.find('.file-name').text(fileName);
            $fileDisplay.find('.file-meta').html('PDF File &nbsp; ' + fileSize);
        }

        // Visual feedback
        var $btn = $(this).closest('.btn-upload-cert, .btn-upload-doc');
        $btn.css('background', '#0a5c50');
        setTimeout(function() {
            $btn.css('background', '');
        }, 500);
    });






    // ==========================================
    //  MARITAL STATUS — SHOW/HIDE SPOUSE
    // ==========================================
    $('#maritalStatus').on('change', function() {
        var val = $(this).val();
        var $spouseField = $('#spouseName').closest('.col-12');
        if (val === 'Single' || val === 'Divorced' || val === 'Widowed') {
            $spouseField.css('opacity', '.5');
            $('#spouseName').prop('disabled', true).val('');
        } else {
            $spouseField.css('opacity', '1');
            $('#spouseName').prop('disabled', false);
        }
    });



    // ============================================
    // LEAVE CIRCLE ANIMATION
    // ============================================
    function animateLeaveCircles() {
        $('.leave-circle').each(function() {
            const $circle = $(this);
            const value = parseFloat($circle.data('value')) || 0;
            const circumference = 2 * Math.PI * 35; // r=35
            const offset = circumference - (value / 100) * circumference;
            const $ring = $circle.find('.progress-ring');

            $ring.css({
                'stroke-dasharray': circumference,
                'stroke-dashoffset': circumference
            });

            // Trigger animation after a short delay
            setTimeout(function() {
                $ring.css('stroke-dashoffset', offset);
            }, 300);
        });
    }

    animateLeaveCircles();

    // ============================================
    // PERFORMANCE CHART (Chart.js)
    // ============================================
    function initPerformanceChart() {
        const ctx = document.getElementById('performanceChart');
        if (!ctx) return;

        const monthLabels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
        const performanceData = [29, 18, 52, 40, 58, 68, 42, 55, 70, 60, 75, 83.2];

        const gradient = ctx.getContext('2d').createLinearGradient(0, 0, 0, 200);
        gradient.addColorStop(0, 'rgba(15, 123, 108, 0.6)');
        gradient.addColorStop(1, 'rgba(15, 123, 108, 0.1)');

        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: monthLabels,
                datasets: [{
                    label: 'Performance %',
                    data: performanceData,
                    backgroundColor: gradient,
                    borderColor: 'rgba(15, 123, 108, 0.8)',
                    borderWidth: 1,
                    borderRadius: 4,
                    barPercentage: 0.6,
                    categoryPercentage: 0.7
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    },
                    tooltip: {
                        backgroundColor: '#1a202c',
                        titleFont: {
                            size: 12
                        },
                        bodyFont: {
                            size: 12
                        },
                        padding: 10,
                        cornerRadius: 8,
                        callbacks: {
                            label: function(context) {
                                return context.parsed.y + '%';
                            }
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        ticks: {
                            stepSize: 20,
                            font: {
                                size: 11
                            },
                            color: '#a0aec0',
                            callback: function(value) {
                                return value + '%';
                            }
                        },
                        grid: {
                            color: 'rgba(0,0,0,0.04)',
                            drawBorder: false
                        },
                        border: {
                            display: false
                        }
                    },
                    x: {
                        ticks: {
                            font: {
                                size: 11
                            },
                            color: '#a0aec0'
                        },
                        grid: {
                            display: false
                        },
                        border: {
                            display: false
                        }
                    }
                },
                animation: {
                    duration: 1200,
                    easing: 'easeOutQuart'
                }
            }
        });
    }

    initPerformanceChart();

    // ============================================
    // HOURS LOGGED CHART (Chart.js)
    // ============================================
    function initHoursChart() {
        const ctx = document.getElementById('hoursChart');
        if (!ctx) return;

        const dayLabels = ['S', 'S', 'M', 'T', 'W', 'T', 'F'];
        const hoursData = [3, 2, 7, 5, 8, 7.5, 6];

        const gradient = ctx.getContext('2d').createLinearGradient(0, 0, 0, 180);
        gradient.addColorStop(0, 'rgba(15, 123, 108, 0.5)');
        gradient.addColorStop(1, 'rgba(15, 123, 108, 0.15)');

        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: dayLabels,
                datasets: [{
                    label: 'Hours',
                    data: hoursData,
                    backgroundColor: gradient,
                    borderColor: 'rgba(15, 123, 108, 0.7)',
                    borderWidth: 1,
                    borderRadius: 4,
                    barPercentage: 0.55,
                    categoryPercentage: 0.7
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    },
                    tooltip: {
                        backgroundColor: '#1a202c',
                        titleFont: {
                            size: 12
                        },
                        bodyFont: {
                            size: 12
                        },
                        padding: 10,
                        cornerRadius: 8,
                        callbacks: {
                            label: function(context) {
                                return context.parsed.y + 'h';
                            }
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 10,
                        ticks: {
                            stepSize: 2,
                            font: {
                                size: 11
                            },
                            color: '#a0aec0',
                            callback: function(value) {
                                return value + 'h';
                            }
                        },
                        grid: {
                            color: 'rgba(0,0,0,0.04)',
                            drawBorder: false
                        },
                        border: {
                            display: false
                        }
                    },
                    x: {
                        ticks: {
                            font: {
                                size: 11
                            },
                            color: '#a0aec0'
                        },
                        grid: {
                            display: false
                        },
                        border: {
                            display: false
                        }
                    }
                },
                animation: {
                    duration: 1000,
                    easing: 'easeOutQuart'
                }
            }
        });
    }

    initHoursChart();

    // ============================================
    // CALENDAR
    // ============================================
    const calendarConfig = {
        currentMonth: 5, // June (0-indexed)
        currentYear: 2025,
        today: 15, // Highlighted as today
        // Attendance data
        attendance: {
            present: [1, 2, 3, 4, 5, 8, 9, 10, 11, 12, 16, 17, 18, 19, 22, 23, 24, 25],
            late: [15, 26, 29],
            onLeave: [6],
            absent: [30]
        }
    };

    function renderCalendar(month, year) {
        const $calBody = $('#calendarBody');
        const $calMonth = $('.calendar-month');

        const monthNames = [
            'January', 'February', 'March', 'April', 'May', 'June',
            'July', 'August', 'September', 'October', 'November', 'December'
        ];

        $calMonth.text(monthNames[month] + ' ' + year);

        const firstDay = new Date(year, month, 1).getDay();
        const daysInMonth = new Date(year, month + 1, 0).getDate();
        const daysInPrevMonth = new Date(year, month, 0).getDate();

        // Adjust for Saturday start (shift by 1)
        let startDay = firstDay; // Sunday = 0
        // Our calendar starts Saturday (0=Sat, 1=Sun, 2=Mon...)
        // Convert: JS Sunday=0 -> our position 1
        let adjustedStart = (firstDay + 1) % 7;

        let html = '';
        let dayCount = 1;
        let nextMonthDay = 1;
        let prevMonthStart = daysInPrevMonth - adjustedStart + 1;

        const totalCells = Math.ceil((daysInMonth + adjustedStart) / 7) * 7;

        for (let i = 0; i < totalCells; i++) {
            if (i % 7 === 0) html += '<tr>';

            if (i < adjustedStart) {
                // Previous month days
                html += '<td class="other-month">' + prevMonthStart + '</td>';
                prevMonthStart++;
            } else if (dayCount > daysInMonth) {
                // Next month days
                html += '<td class="other-month">' + nextMonthDay + '</td>';
                nextMonthDay++;
            } else {
                let classes = [];
                let dayOfWeek = i % 7;

                // Weekend columns (Thursday=5, Friday=6 in our Sat-start layout)
                // Actually in the design: S S M T W T F
                // Position 5 = Thursday, 6 = Friday
                // Weekend highlighting for Saturdays and Sundays (position 0 and 1)
                if (dayOfWeek === 5 || dayOfWeek === 6) {
                    classes.push('weekend');
                }

                // Today
                if (dayCount === calendarConfig.today && month === 5 && year === 2025) {
                    classes.push('today');
                }

                html += '<td class="' + classes.join(' ') + '">' + dayCount + '</td>';
                dayCount++;
            }

            if (i % 7 === 6) html += '</tr>';
        }

        $calBody.html(html);
    }

    renderCalendar(calendarConfig.currentMonth, calendarConfig.currentYear);

    // Calendar Navigation
    $('#calPrev').on('click', function() {
        calendarConfig.currentMonth--;
        if (calendarConfig.currentMonth < 0) {
            calendarConfig.currentMonth = 11;
            calendarConfig.currentYear--;
        }
        renderCalendar(calendarConfig.currentMonth, calendarConfig.currentYear);
    });

    $('#calNext').on('click', function() {
        calendarConfig.currentMonth++;
        if (calendarConfig.currentMonth > 11) {
            calendarConfig.currentMonth = 0;
            calendarConfig.currentYear++;
        }
        renderCalendar(calendarConfig.currentMonth, calendarConfig.currentYear);
    });



    // ============================================
    // DOCUMENT ITEM CLICK
    // ============================================
    $('.doc-item').on('click', function() {
        const docName = $(this).find('.doc-name').text();
        console.log('Opening document:', docName);
        // Add document preview/download logic here
    });

    // ============================================
    // COUNTER ANIMATION FOR STATS
    // ============================================
    function animateCounters() {
        $('.hours-total').each(function() {
            const $this = $(this);
            const target = parseFloat($this.text());
            $({
                count: 0
            }).animate({
                count: target
            }, {
                duration: 1500,
                easing: 'swing',
                step: function() {
                    $this.text(Math.floor(this.count * 10) / 10 + ' hr');
                },
                complete: function() {
                    $this.text(target + ' hr');
                }
            });
        });
    }

    // Intersection Observer for animation on scroll
    if ('IntersectionObserver' in window) {
        const observer = new IntersectionObserver(function(entries) {
            entries.forEach(function(entry) {
                if (entry.isIntersecting) {
                    $(entry.target).addClass('animated');
                    if ($(entry.target).hasClass('hours-total')) {
                        animateCounters();
                    }
                    observer.unobserve(entry.target);
                }
            });
        }, {
            threshold: 0.3
        });

        document.querySelectorAll('.card-custom').forEach(function(el) {
            observer.observe(el);
        });
    }

    // ============================================
    // TAB NAVIGATION - SMOOTH SCROLL
    // ============================================
    $('#employeeTabs .nav-link').on('click', function() {
        // Scroll tab container to show active tab
        const $tabNav = $(this).closest('.tab-navigation');
        const tabLeft = $(this).position().left;
        const navScroll = $tabNav.scrollLeft();
        $tabNav.animate({
            scrollLeft: navScroll + tabLeft - 20
        }, 300);
    });

    // ============================================
    // SOCIAL ICON HOVER EFFECTS
    // ============================================
    $('.social-icon').on('mouseenter', function() {
        $(this).css('transform', 'translateY(-3px) scale(1.05)');
    }).on('mouseleave', function() {
        $(this).css('transform', 'translateY(0) scale(1)');
    });

    // Alert close buttons
    $('.alert-close').click(function() {
        $(this).closest('.alert-banner').fadeOut();
    });





})(jQuery);