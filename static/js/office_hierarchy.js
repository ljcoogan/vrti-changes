const OfficeHierarchy = (function () {
    'use strict';

    var MAX_HOLDERS = 8;
    var MAX_OFFICES = 20;

    function extractYear(d) {
        if (!d) return null;
        var m = d.match(/(\d{4})/);
        return m ? parseInt(m[1], 10) : null;
    }

    // Formats yyyy-mm-dd, dd/mm/yyyy, or plain year strings as "30 Jul 1534"
    function formatFullDate(d) {
        if (!d) return '';
        var months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
        // ISO format yyyy-mm-dd
        var iso = d.match(/^(\d{4})-(\d{2})-(\d{2})/);
        if (iso) {
            var day = parseInt(iso[3], 10);
            var mon = parseInt(iso[2], 10) - 1;
            return day + ' ' + months[mon] + ' ' + iso[1];
        }
        // dd/mm/yyyy format
        var dmy = d.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})/);
        if (dmy) {
            var day2 = parseInt(dmy[1], 10);
            var mon2 = parseInt(dmy[2], 10) - 1;
            return day2 + ' ' + months[mon2] + ' ' + dmy[3];
        }
        // Plain year
        var yr = d.match(/^(\d{4})$/);
        if (yr) return yr[1];
        return d;
    }

    function entityLink(uri) {
        return uri.replace(/https:\/\/(kb|kg)\.virtualtreasury\.ie\//, '/entity-card/');
    }

    function esc(s) { return $('<span>').text(s || '').html(); }

    function fixName(n) {
        if (!n) return 'Unknown';
        if (n.indexOf(',') > -1) {
            var p = n.split(',');
            if (p.length === 2 && p[1].trim()) return p[1].trim() + ' ' + p[0].trim();
        }
        return n;
    }

    function holderDateStr(h) {
        var sf = formatFullDate(h.startDate), ef = formatFullDate(h.endDate);
        var prefix = h.estimated ? '(estimated) ' : '';
        if (sf && ef) return prefix + sf + ' \u2013 ' + ef;
        if (sf) return prefix + sf;
        if (ef) return 'until ' + ef;
        return prefix + 'unknown date';
    }

    function holderSortKey(h) {
        return extractYear(h.startDate) || extractYear(h.endDate) || Infinity;
    }

    function officeSortKey(office) {
        var holders = office.holders || [];
        var min = Infinity;
        holders.forEach(function (h) {
            var k = holderSortKey(h);
            if (k < min) min = k;
        });
        return min;
    }

    // Sorts offices and their holders by earliest date.
    // If an office has no date, it gets put at the end.
    function sortOfficesAndHolders(offices) {
        offices.forEach(function (o) {
            if (o.holders) {
                o.holders.sort(function (a, b) { return holderSortKey(a) - holderSortKey(b); });
            }
        });
        offices.sort(function (a, b) { return officeSortKey(a) - officeSortKey(b); });
    }

    function computeYearCounts(offices) {
        var counts = {};
        (offices || []).forEach(function (o) {
            (o.holders || []).forEach(function (h) {
                var sy = extractYear(h.startDate);
                var ey = extractYear(h.endDate);
                if (sy && ey && sy <= ey) {
                    for (var y = sy; y <= ey; y++) {
                        counts[y] = (counts[y] || 0) + 1;
                    }
                } else if (sy) {
                    counts[sy] = (counts[sy] || 0) + 1;
                } else if (ey) {
                    counts[ey] = (counts[ey] || 0) + 1;
                }
            });
        });
        return counts;
    }

    function renderTimelineBars($tl, yearCounts) {
        var decadeCounts = {};
        $tl.find('.decade').each(function () {
            var decade = parseInt($(this).attr('data-decade'), 10);
            if (isNaN(decade)) return;
            var total = 0;
            for (var y = decade; y < decade + 100; y++) {
                total += (yearCounts[y] || 0);
            }
            decadeCounts[decade] = total;
        });
        var maxCount = Math.max(1, Math.max.apply(null,
            Object.values(decadeCounts).length ? Object.values(decadeCounts) : [0]));
        $tl.find('.decade').each(function () {
            var decade = parseInt($(this).attr('data-decade'), 10);
            if (isNaN(decade)) return;
            var count = decadeCounts[decade] || 0;
            $(this).attr('data-total', count);
            $(this).find('.bar').remove();
            if (count > 0) {
                var height = (Math.log(count + 1) / Math.log(maxCount + 1)) * 100;
                $(this).append(
                    '<div class="bar" style="height:' + height + '%; background-color:var(--dark-green);" ' +
                    'title="' + count + ' people (' + decade + '\u2013' + (decade + 99) + ')"></div>'
                );
            }
        });
    }

    function buildSlider($parent, onFilter, onClear, offices) {
        var html = '<div class="module-search-pg mb-4">' +
            '<div class="container-timeline" style="position:relative;">' +
            '<div class="d-flex justify-content-between align-items-center mb-4">' +
            '<small>Date Filter</small>' +
            '<div>' +
            '<button type="button" class="btn btn-sm btn-no-border" id="hierarchy-apply-date">Apply Date Filter</button>' +
            '<button type="button" class="btn btn-sm btn-link" id="hierarchy-clear-date" style="display:none;">Clear</button>' +
            '</div></div>' +
            '<div class="spg-date-filter d-none d-lg-block">' +
            '<div class="base">' +
            '<div class="range-base"><div id="hierarchy-date-range" class="range"></div></div>' +
            '<div class="timeline"></div>' +
            '</div></div>' +
            '</div></div>';
        var $wrap = $(html);
        var $tl = $wrap.find('.timeline');
        for (var d = 1100; d <= 2000; d += 100) {
            $tl.append('<div class="decade" data-decade="' + d + '"><div class="seculo"><span>' + d + '</span></div></div>');
        }
        $parent.append($wrap);

        // Render histogram bars from holder year data
        if (offices) {
            var yearCounts = computeYearCounts(offices);
            renderTimelineBars($tl, yearCounts);
        }

        var el = document.getElementById('hierarchy-date-range');
        function createSlider() {
            if (!el || typeof noUiSlider === 'undefined') return;
            if (el.noUiSlider) return;
            // Wait until the element has a non-zero width
            if (el.offsetWidth === 0) {
                setTimeout(createSlider, 50);
                return;
            }
            noUiSlider.create(el, {
                start: [1100, 2024], step: 1, connect: true, tooltips: true,
                range: { min: 1100, max: 2024 },
                format: wNumb({ decimals: 0 })
            });
            // Force a reset of handle positions after creation to fix initial layout
            setTimeout(function () {
                if (el.noUiSlider) el.noUiSlider.set([1100, 2024]);
            }, 100);
            $('#hierarchy-apply-date').on('click', function () {
                var v = el.noUiSlider.get();
                onFilter(parseInt(v[0], 10), parseInt(v[1], 10));
                $('#hierarchy-clear-date').show();
            });
            $('#hierarchy-clear-date').on('click', function () {
                el.noUiSlider.set([1100, 2024]);
                onClear();
                $(this).hide();
            });
        }
        requestAnimationFrame(function () { requestAnimationFrame(createSlider); });
    }

    function renderTree(opts) {
        var offices = opts.offices || [];

        sortOfficesAndHolders(offices);

        var isCurrentOrg = !!opts.highlightOrg;

        var $root = $('<ul class="hierarchy-tree"></ul>');
        var $orgLi = $('<li class="hierarchy-node hierarchy-root"></li>');
        if (isCurrentOrg) $orgLi.addClass('highlighted');
        var orgLink = opts.orgUri ? entityLink(opts.orgUri) : '#';
        var orgCls = 'hierarchy-node-link hierarchy-org-link' + (isCurrentOrg ? ' fw-bold' : '');
        var $orgContent = $(
            '<div class="hierarchy-node-content">' +
            '<span class="hierarchy-toggle expanded">&#9654;</span>' +
            '<a href="' + orgLink + '" class="' + orgCls + '">' + esc(opts.orgName || 'Organisation') + '</a>' +
            '<span class="hierarchy-date">' + offices.length + ' office' + (offices.length !== 1 ? 's' : '') + '</span>' +
            '</div>'
        );
        $orgLi.append($orgContent);

        var $officeUl = $('<ul></ul>');
        var visible = offices.slice(0, MAX_OFFICES);
        var hidden = offices.slice(MAX_OFFICES);
        visible.forEach(function (o) { $officeUl.append(renderOfficeNode(o, opts)); });
        if (hidden.length) {
            var $overflow = $('<div style="display:none"></div>');
            hidden.forEach(function (o) { $overflow.append(renderOfficeNode(o, opts)); });
            $officeUl.append($overflow);
            var $more = $('<li class="hierarchy-node"><button class="hierarchy-show-more">... show ' + hidden.length + ' more</button></li>');
            $more.find('button').on('click', function () { $overflow.show(); $more.remove(); });
            $officeUl.append($more);
        }
        $orgLi.append($officeUl);
        $root.append($orgLi);
        $orgContent.find('.hierarchy-toggle').on('click', function (e) {
            e.stopPropagation();
            $(this).toggleClass('expanded');
            $officeUl.slideToggle(150);
        });
        return $root;
    }

    function renderOfficeNode(office, opts) {
        var holders = office.holders || [];
        var hasHolders = holders.length > 0;
        var isHighlighted = (opts.highlightOffice && office.office === opts.highlightOffice);
        if (opts.personOfficeUris && opts.personOfficeUris.has(office.office)) {
            isHighlighted = true;
        }
        var containsPerson = false;
        var highlightIndices = [];
        if (opts.highlightPerson) {
            holders.forEach(function (h, i) {
                if (h.person === opts.highlightPerson) {
                    containsPerson = true;
                    highlightIndices.push(i);
                }
            });
        }
        var shouldExpand = isHighlighted || containsPerson;

        var $li = $('<li class="hierarchy-node hierarchy-office-node"></li>');
        if (isHighlighted) $li.addClass('highlighted');

        var years = holders.map(function (h) { return extractYear(h.startDate); }).filter(Boolean);
        var minY = years.length ? Math.min.apply(null, years) : '';
        var maxY = years.length ? Math.max.apply(null, years) : '';
        $li.attr('data-min-year', minY).attr('data-max-year', maxY);

        var badge = hasHolders
            ? ' <span class="hierarchy-date">(' + holders.length + ' holder' + (holders.length > 1 ? 's' : '') + ')</span>'
            : ' <span class="hierarchy-date">(no holders)</span>';
        var toggleCls = hasHolders ? (shouldExpand ? 'expanded' : '') : 'no-children';
        var officeLinkCls = 'hierarchy-node-link' + (isHighlighted ? ' fw-bold' : '');
        var $content = $(
            '<div class="hierarchy-node-content">' +
            '<span class="hierarchy-toggle ' + toggleCls + '">&#9654;</span>' +
            '<i class="bi bi-building me-1" style="color:#6c757d;font-size:0.85rem;"></i>' +
            '<a href="' + entityLink(office.office) + '" class="' + officeLinkCls + '">' + esc(office.name) + '</a>' +
            badge +
            '</div>'
        );
        $li.append($content);

        if (hasHolders) {
            var $childUl = $('<ul></ul>');
            if (!shouldExpand) $childUl.hide();

            var windowStart, windowEnd;
            if (containsPerson && highlightIndices.length > 0) {
                // Ensure all instances of the highlighted person are visible
                var minIdx = Math.min.apply(null, highlightIndices);
                var maxIdx = Math.max.apply(null, highlightIndices);
                var span = maxIdx - minIdx + 1;
                var windowSize = Math.max(MAX_HOLDERS, span);
                // Center the window around all highlighted entries
                var padding = Math.floor((windowSize - span) / 2);
                windowStart = Math.max(0, minIdx - padding);
                windowEnd = windowStart + windowSize;
                if (windowEnd > holders.length) {
                    windowEnd = holders.length;
                    windowStart = Math.max(0, windowEnd - windowSize);
                }
            } else {
                windowStart = 0;
                windowEnd = Math.min(holders.length, MAX_HOLDERS);
            }

            var before = holders.slice(0, windowStart);
            var vis = holders.slice(windowStart, windowEnd);
            var after = holders.slice(windowEnd);

            // "Show earlier" button at top
            if (before.length) {
                var $bo = $('<div style="display:none"></div>');
                before.forEach(function (h) { $bo.append(renderHolderNode(h, opts)); });
                $childUl.append($bo);
                var $be = $('<li class="hierarchy-node"><button class="hierarchy-show-more hierarchy-show-earlier">&#9650; show ' + before.length + ' earlier</button></li>');
                $be.find('button').on('click', function () { $bo.show(); $be.remove(); });
                $childUl.append($be);
            }

            vis.forEach(function (h) { $childUl.append(renderHolderNode(h, opts)); });

            // "Show more" button at bottom
            if (after.length) {
                var $ao = $('<div style="display:none"></div>');
                after.forEach(function (h) { $ao.append(renderHolderNode(h, opts)); });
                $childUl.append($ao);
                var $am = $('<li class="hierarchy-node"><button class="hierarchy-show-more">&#9660; show ' + after.length + ' more</button></li>');
                $am.find('button').on('click', function () { $ao.show(); $am.remove(); });
                $childUl.append($am);
            }

            $li.append($childUl);
            $content.find('.hierarchy-toggle').on('click', function (e) {
                e.stopPropagation();
                $(this).toggleClass('expanded');
                $childUl.slideToggle(150);
            });
        }
        return $li;
    }

    function renderHolderNode(holder, opts) {
        var name = fixName(holder.name);
        var dateStr = holderDateStr(holder);
        var titleStr = holder.title ? esc(holder.title) : '';
        var isCurrent = (opts.highlightPerson && holder.person === opts.highlightPerson);
        var $li = $('<li class="hierarchy-node hierarchy-holder-node"></li>');
        if (isCurrent) $li.addClass('highlighted');
        var startYear = extractYear(holder.startDate);
        var endYear = extractYear(holder.endDate);
        if (startYear) $li.attr('data-start-year', startYear);
        if (endYear) $li.attr('data-end-year', endYear);
        $li.html(
            '<div class="hierarchy-node-content">' +
            '<span class="hierarchy-toggle no-children">&#9654;</span>' +
            '<i class="bi bi-person me-1" style="color:#6c757d;font-size:0.85rem;"></i>' +
            '<a href="' + entityLink(holder.person) + '" class="hierarchy-node-link' + (isCurrent ? ' fw-bold' : '') + '">' + esc(name) + '</a>' +
            (titleStr ? ' <span class="hierarchy-title">' + titleStr + '</span>' : '') +
            (dateStr ? ' <span class="hierarchy-date' + (holder.estimated ? ' hierarchy-estimated' : '') + '">' + dateStr + '</span>' : '') +
            '</div>'
        );
        return $li;
    }

    function expandAll($tree) {
        $tree.find('.hierarchy-toggle').addClass('expanded');
        $tree.find('.hierarchy-node > ul, .hierarchy-node > div').show();
        $tree.find('.hierarchy-show-more').closest('.hierarchy-node').remove();
    }

    function collapseAll($tree) {
        $tree.find('.hierarchy-office-node > ul').slideUp(150);
        $tree.find('.hierarchy-office-node > .hierarchy-node-content .hierarchy-toggle').removeClass('expanded');
    }

    function filterByDate($tree, startYear, endYear, $container) {
        $tree.find('.hierarchy-office-node').each(function () {
            var $n = $(this);
            var mn = parseInt($n.attr('data-min-year'), 10);
            var mx = parseInt($n.attr('data-max-year'), 10);
            if (!mn && !mx) { $n.removeClass('date-hidden'); return; }
            var os = mn || 0, oe = mx || 9999;
            $n.toggleClass('date-hidden', !(os <= endYear && oe >= startYear));
        });
        $tree.find('.hierarchy-holder-node').each(function () {
            var $h = $(this);
            var sy = parseInt($h.attr('data-start-year'), 10);
            var ey = parseInt($h.attr('data-end-year'), 10);
            if (!sy && !ey) { $h.removeClass('date-hidden'); return; }
            var hs = sy || 0, he = ey || 9999;
            $h.toggleClass('date-hidden', !(hs <= endYear && he >= startYear));
        });
        if ($container) {
            $container.find('.td-branch[data-start-year], .td-branch[data-end-year]').each(function () {
                var $b = $(this);
                var sy = parseInt($b.attr('data-start-year'), 10);
                var ey = parseInt($b.attr('data-end-year'), 10);
                if (!sy && !ey) { $b.removeClass('date-hidden'); return; }
                var hs = sy || 0, he = ey || 9999;
                $b.toggleClass('date-hidden', !(hs <= endYear && he >= startYear));
            });
        }
    }

    function clearDateFilter($tree, $container) {
        $tree.find('.hierarchy-office-node').removeClass('date-hidden');
        $tree.find('.hierarchy-holder-node').removeClass('date-hidden');
        if ($container) {
            $container.find('.td-branch[data-start-year], .td-branch[data-end-year]').removeClass('date-hidden');
        }
    }

    // Tree view

    function renderTopDownTree(opts) {
        var offices = opts.offices || [];
        sortOfficesAndHolders(offices);

        var $wrapper = $('<div class="td-tree-wrapper"></div>');
        var $scrollArea = $('<div class="td-tree-scroll"></div>');

        var isCurrentOrg = !!opts.highlightOrg;
        var orgLink = opts.orgUri ? entityLink(opts.orgUri) : '#';
        var $orgNode = $(
            '<div class="td-node td-org-node' + (isCurrentOrg ? ' td-highlighted' : '') + '">' +
            '<a href="' + orgLink + '" class="td-node-link">' +
            '<i class="bi bi-diagram-3 me-1"></i>' + esc(opts.orgName || 'Organisation') +
            '</a>' +
            '<span class="td-node-badge">' + offices.length + ' office' + (offices.length !== 1 ? 's' : '') + '</span>' +
            '</div>'
        );

        var $root = $('<div class="td-tree"></div>');
        $root.append($orgNode);

        if (offices.length > 0) {
            var $officeRow = $('<div class="td-children"></div>');
            var displayOffices = offices.slice(0, MAX_OFFICES);
            var hiddenOffices = offices.slice(MAX_OFFICES);

            displayOffices.forEach(function (office) {
                $officeRow.append(renderTopDownOfficeNode(office, opts));
            });

            if (hiddenOffices.length) {
                var $moreContainer = $('<div class="td-branch td-overflow-branch"></div>');
                var $moreBtn = $('<button class="hierarchy-show-more td-show-more">+ ' + hiddenOffices.length + ' more offices</button>');
                $moreContainer.append($moreBtn);
                $moreBtn.on('click', function () {
                    $moreContainer.remove();
                    hiddenOffices.forEach(function (office) {
                        $officeRow.append(renderTopDownOfficeNode(office, opts));
                    });
                });
                $officeRow.append($moreContainer);
            }

            $root.append($officeRow);
        }

        $scrollArea.append($root);
        $wrapper.append($scrollArea);
        return $wrapper;
    }

    function renderTopDownOfficeNode(office, opts) {
        var holders = office.holders || [];
        var hasHolders = holders.length > 0;
        var isHighlighted = (opts.highlightOffice && office.office === opts.highlightOffice);
        if (opts.personOfficeUris && opts.personOfficeUris.has(office.office)) {
            isHighlighted = true;
        }

        var containsPerson = false;
        if (opts.highlightPerson) {
            holders.forEach(function (h) {
                if (h.person === opts.highlightPerson) containsPerson = true;
            });
        }

        var $branch = $('<div class="td-branch"></div>');

        var years = holders.map(function (h) { return extractYear(h.startDate); }).filter(Boolean);
        var minY = years.length ? Math.min.apply(null, years) : '';
        var maxY = years.length ? Math.max.apply(null, years) : '';
        $branch.attr('data-min-year', minY).attr('data-max-year', maxY);

        var holderBadge = hasHolders
            ? holders.length + ' holder' + (holders.length > 1 ? 's' : '')
            : 'no holders';

        var $officeNode = $(
            '<div class="td-node td-office-node' + (isHighlighted ? ' td-highlighted' : '') + '">' +
            '<a href="' + entityLink(office.office) + '" class="td-node-link">' +
            '<i class="bi bi-building me-1"></i>' + esc(office.name) +
            '</a>' +
            '<span class="td-node-badge">' + holderBadge + '</span>' +
            '</div>'
        );
        $branch.append($officeNode);

        if (hasHolders) {
            var $holderRow = $('<div class="td-children td-holder-children"></div>');
            var maxShow = 5;
            var displayHolders = holders.slice(0, maxShow);
            var hiddenHolders = holders.slice(maxShow);

            // If highlighting a person, ensure they are visible
            if (containsPerson) {
                var highlighted = [];
                var others = [];
                holders.forEach(function (h) {
                    if (h.person === opts.highlightPerson) highlighted.push(h);
                    else others.push(h);
                });
                displayHolders = highlighted.concat(others.slice(0, Math.max(0, maxShow - highlighted.length)));
                var displaySet = new Set(displayHolders);
                hiddenHolders = holders.filter(function (h) { return !displaySet.has(h); });
            }

            displayHolders.forEach(function (h) {
                $holderRow.append(renderTopDownHolderNode(h, opts));
            });

            if (hiddenHolders.length > 0) {
                var $moreContainer = $('<div class="td-branch td-overflow-branch"></div>');
                var $moreBtn = $('<button class="hierarchy-show-more td-show-more">+ ' + hiddenHolders.length + ' more</button>');
                $moreContainer.append($moreBtn);
                $moreBtn.on('click', function () {
                    $moreContainer.remove();
                    hiddenHolders.forEach(function (h) {
                        $holderRow.append(renderTopDownHolderNode(h, opts));
                    });
                });
                $holderRow.append($moreContainer);
            }

            var startExpanded = isHighlighted || containsPerson;
            if (!startExpanded) $holderRow.hide();

            $officeNode.css('cursor', 'pointer');
            $officeNode.on('click', function (e) {
                if ($(e.target).closest('a').length) return;
                $holderRow.slideToggle(200);
                $officeNode.toggleClass('td-expanded');
            });
            if (startExpanded) $officeNode.addClass('td-expanded');

            $branch.append($holderRow);
        }

        return $branch;
    }

    function renderTopDownHolderNode(holder, opts) {
        var name = fixName(holder.name);
        var dateStr = holderDateStr(holder);
        var titleStr = holder.title ? esc(holder.title) : '';
        var isCurrent = (opts.highlightPerson && holder.person === opts.highlightPerson);

        var $branch = $('<div class="td-branch"></div>');
        var startYear = extractYear(holder.startDate);
        var endYear = extractYear(holder.endDate);
        if (startYear) $branch.attr('data-start-year', startYear);
        if (endYear) $branch.attr('data-end-year', endYear);
        var $node = $(
            '<div class="td-node td-holder-node' + (isCurrent ? ' td-highlighted' : '') + '">' +
            '<a href="' + entityLink(holder.person) + '" class="td-node-link">' +
            '<i class="bi bi-person me-1"></i>' + esc(name) +
            '</a>' +
            (titleStr ? '<span class="td-node-title">' + titleStr + '</span>' : '') +
            (dateStr ? '<span class="td-node-date' + (holder.estimated ? ' td-estimated' : '') + '">' + dateStr + '</span>' : '') +
            '</div>'
        );
        $branch.append($node);
        return $branch;
    }

    // Controls and toggles

    function buildControls($container, $listView, opts, count) {
        var $bar = $(
            '<div class="d-flex justify-content-between align-items-center flex-wrap mb-3 hierarchy-controls">' +
            '<small class="text-muted">' + count + ' office' + (count !== 1 ? 's' : '') + '</small>' +
            '<div class="d-flex align-items-center gap-2">' +
            '<div class="hierarchy-view-toggle btn-group btn-group-sm" role="group">' +
            '<button type="button" class="btn btn-outline-secondary active" data-view="list" title="List view"><i class="bi bi-list-ul"></i> List</button>' +
            '<button type="button" class="btn btn-outline-secondary" data-view="tree" title="Tree view"><i class="bi bi-diagram-3"></i> Tree</button>' +
            '</div>' +
            '<label class="hierarchy-toggle-holders d-flex align-items-center gap-1 ms-2" title="Show or hide officeholders">' +
            '<input type="checkbox" class="form-check-input" checked> <small>Show holders</small>' +
            '</label>' +
            '<button class="hierarchy-expand-all">Expand All</button>' +
            '<button class="hierarchy-expand-all ms-1">Collapse All</button>' +
            '</div></div>'
        );
        $container.append($bar);

        var btns = $bar.find('.hierarchy-expand-all');
        btns.eq(0).on('click', function () { expandAll($listView); });
        btns.eq(1).on('click', function () { collapseAll($listView); });

        // Holders toggle
        var $holdersCheckbox = $bar.find('.hierarchy-toggle-holders input');
        $holdersCheckbox.on('change', function () {
            var show = $(this).is(':checked');
            // List view: toggle holder nodes and holder counts
            $listView.find('.hierarchy-holder-node').toggle(show);
            $listView.find('.hierarchy-show-more, .hierarchy-show-earlier').closest('.hierarchy-node').toggle(show);
            // Tree view: toggle holder children rows and badges
            if ($treeView) {
                $treeView.find('.td-holder-children').toggle(show);
                $treeView.find('.td-node-badge').toggle(show);
                $listView.find('.hierarchy-office-node > .hierarchy-node-content .hierarchy-date').toggle(show);
            }
        });

        // View toggle
        var $treeView = null;
        $bar.find('.hierarchy-view-toggle .btn').on('click', function () {
            var $btn = $(this);
            $bar.find('.hierarchy-view-toggle .btn').removeClass('active');
            $btn.addClass('active');

            var view = $btn.data('view');
            var holdersVisible = $holdersCheckbox.is(':checked');
            if (view === 'tree') {
                if (!$treeView) {
                    $treeView = renderTopDownTree(opts);
                    $container.append($treeView);
                }
                $listView.hide();
                $treeView.show();
                btns.css('visibility', 'hidden');
                if (!holdersVisible) {
                    $treeView.find('.td-holder-children').hide();
                    $treeView.find('.td-node-badge').hide();
                }
            } else {
                if ($treeView) $treeView.hide();
                $listView.show();
                btns.css('visibility', 'visible');
                if (!holdersVisible) {
                    $listView.find('.hierarchy-holder-node').hide();
                    $listView.find('.hierarchy-show-more, .hierarchy-show-earlier').closest('.hierarchy-node').hide();
                }
            }
        });
    }

    function initForOrganisation(containerId, orgId, orgName, orgUri) {
        var $c = $('#' + containerId);
        if (!$c.length) return;
        $c.html('<div class="hierarchy-loading"><div class="spinner-border spinner-border-sm" role="status"></div> Loading hierarchy...</div>');

        $.get('/kg/organisation/' + orgId + '/hierarchy')
            .done(function (offices) {
                $c.empty();
                if (!offices || !offices.length) {
                    $c.html('<div class="hierarchy-empty">No offices found for this organisation.</div>');
                    return;
                }
                $('#hierarchy-section').show();
                var treeOpts = { offices: offices, orgName: orgName || 'Organisation', orgUri: orgUri || '', highlightOrg: true };
                var $tree = renderTree(treeOpts);
                buildSlider($c,
                    function (s, e) { filterByDate($tree, s, e, $c); },
                    function () { clearDateFilter($tree, $c); },
                    offices
                );
                buildControls($c, $tree, treeOpts, offices.length);
                $c.append($tree);
            })
            .fail(function () {
                $c.html('<div class="hierarchy-empty">Could not load office hierarchy.</div>');
            });
    }

    function initForOffice(containerId, officeUri, officeId) {
        var $c = $('#' + containerId);
        if (!$c.length) return;
        $c.html('<div class="hierarchy-loading"><div class="spinner-border spinner-border-sm" role="status"></div> Loading hierarchy...</div>');

        $.get('/kg/office/' + officeId + '/organisation')
            .done(function (orgs) {
                if (!orgs || !orgs.length) {
                    $c.html('<div class="hierarchy-empty">No organisation found for this office.</div>');
                    return;
                }
                var org = orgs[0];
                var orgUri = org.org || '';
                var orgId = orgUri
                    .replace('https://kg.virtualtreasury.ie/organisation/', '')
                    .replace('https://kg.virtualtreasury.ie/org/', '');

                $.get('/kg/organisation/' + orgId + '/hierarchy')
                    .done(function (offices) {
                        $c.empty();
                        if (!offices || !offices.length) {
                            $c.html('<div class="hierarchy-empty">No offices in this organisation.</div>');
                            return;
                        }
                        $('#hierarchy-section').show();
                        var treeOpts = {
                            offices: offices,
                            orgName: org.name || 'Organisation',
                            orgUri: orgUri,
                            highlightOffice: officeUri
                        };
                        var $tree = renderTree(treeOpts);
                        buildSlider($c,
                            function (s, e) { filterByDate($tree, s, e, $c); },
                            function () { clearDateFilter($tree, $c); },
                            offices
                        );
                        buildControls($c, $tree, treeOpts, offices.length);
                        $c.append($tree);
                    })
                    .fail(function () {
                        $c.html('<div class="hierarchy-empty">Could not load hierarchy.</div>');
                    });
            })
            .fail(function () {
                $c.html('<div class="hierarchy-empty">Could not load organisation data.</div>');
            });
    }

    function initForPerson(containerId, personId, personUri) {
        var $c = $('#' + containerId);
        if (!$c.length) return;
        $c.html('<div class="hierarchy-loading"><div class="spinner-border spinner-border-sm" role="status"></div> Loading hierarchy...</div>');

        $.get('/kg/person/' + personId + '/offices')
            .done(function (personOffices) {
                if (!personOffices || !personOffices.length) {
                    $c.html('<div class="hierarchy-empty">This person does not hold any known offices.</div>');
                    return;
                }
                var personOfficeUris = new Set(personOffices.map(function (o) { return o.office; }));
                var orgPromises = personOffices.map(function (o) {
                    var oid = o.office.replace('https://kg.virtualtreasury.ie/office/', '');
                    return $.get('/kg/office/' + oid + '/organisation')
                        .then(function (orgs) { return { office: o, orgs: orgs || [] }; },
                              function ()     { return $.Deferred().resolve({ office: o, orgs: [] }); });
                });
                $.when.apply($, orgPromises).then(function () {
                    var results = orgPromises.length === 1 ? [arguments[0]] : Array.prototype.slice.call(arguments);
                    doPersonRender($c, results, personOfficeUris, personUri);
                });
            })
            .fail(function () {
                $c.html('<div class="hierarchy-empty">Could not load office data.</div>');
            });
    }

    function doPersonRender($c, pairs, personOfficeUris, personUri) {
        var orgMap = {};
        pairs.forEach(function (pair) {
            if (pair.orgs.length) {
                var org = pair.orgs[0];
                var orgUri = org.org || '';
                var orgId = orgUri
                    .replace('https://kg.virtualtreasury.ie/organisation/', '')
                    .replace('https://kg.virtualtreasury.ie/org/', '');
                if (!orgMap[orgId]) {
                    orgMap[orgId] = { orgName: org.name, orgUri: orgUri };
                }
            }
        });
        var orgIds = Object.keys(orgMap);
        if (!orgIds.length) {
            $c.html('<div class="hierarchy-empty">No hierarchy data available.</div>');
            return;
        }
        $c.empty();
        $('#hierarchy-section').show();
        var completed = 0;
        orgIds.forEach(function (orgId) {
            var info = orgMap[orgId];
            var $block = $('<div class="mb-4"></div>');
            $block.html('<div class="hierarchy-loading"><div class="spinner-border spinner-border-sm" role="status"></div></div>');
            $c.append($block);
            $.get('/kg/organisation/' + orgId + '/hierarchy')
                .done(function (offices) {
                    $block.empty();
                    if (!offices || !offices.length) {
                        $block.html('<div class="hierarchy-empty">No offices found.</div>');
                        return;
                    }
                    var treeOpts = {
                        offices: offices,
                        orgName: info.orgName || 'Organisation',
                        orgUri: info.orgUri,
                        highlightPerson: personUri,
                        personOfficeUris: personOfficeUris
                    };
                    var $tree = renderTree(treeOpts);
                    if (completed === 0) {
                        buildSlider($block,
                            function (s, e) { $c.find('.hierarchy-tree').each(function () { filterByDate($(this), s, e, $c); }); },
                            function () { $c.find('.hierarchy-tree').each(function () { clearDateFilter($(this), $c); }); },
                            offices
                        );
                    }
                    buildControls($block, $tree, treeOpts, offices.length);
                    $block.append($tree);
                })
                .fail(function () {
                    $block.html('<div class="hierarchy-empty">Could not load hierarchy.</div>');
                })
                .always(function () {
                    completed++;
                });
        });
    }

    return {
        initForOrganisation: initForOrganisation,
        initForOffice: initForOffice,
        initForPerson: initForPerson
    };
})();
