$(document).ready(function() {
    // Open the first accordion panel by default
    $('#entity-info-accordion-1 .collapse').collapse('show');

    // Fetch relationships for this office
    const resourceUri = $("#resource-uri").attr("data-uri");
    if (resourceUri) {
        const officeId = resourceUri.replace("https://kg.virtualtreasury.ie/office/", "");
        fetchOfficeHolders(officeId);
        fetchOfficeOrganisation(officeId);
    }
});

function fetchOfficeHolders(officeId) {
    $.ajax({
        url: `/kg/office/${officeId}/holders`,
        type: 'GET',
        success: function(holders) {
            if (holders.length > 0) {
                populateHoldersTable(holders);
                $("#office-holders-section").show();
            }
        },
        error: function(xhr, status, error) {
            console.error("Error fetching office holders: ", error);
        }
    });
}

function populateHoldersTable(holders) {
    const tbody = $("#tbl-office-holders tbody");
    tbody.empty();

    const months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
    function fmtDate(raw) {
        if (!raw) return '';
        // ISO yyyy-mm-dd
        var iso = raw.match(/^(\d{4})-(\d{2})-(\d{2})/);
        if (iso) return parseInt(iso[3],10) + ' ' + months[parseInt(iso[2],10)-1] + ' ' + iso[1];
        // dd/mm/yyyy
        var dmy = raw.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})/);
        if (dmy) return parseInt(dmy[1],10) + ' ' + months[parseInt(dmy[2],10)-1] + ' ' + dmy[3];
        return raw;
    }

    holders.forEach(function(holder) {
        const personName = holder.name || 'Unknown Person';
        const personUri = holder.person || '';
        const startDate = fmtDate(holder.startDate);
        const endDate = fmtDate(holder.endDate);
        const dateRange = startDate || endDate ? `${startDate || '?'} – ${endDate || '?'}` : 'Unknown';

        const row = `
            <tr class="clickable-row" data-url="${personUri}">
                <td><a href="${createRedirectLink(personUri)}" class="text-decoration-none">${personName}</a></td>
                <td>${dateRange}</td>
            </tr>
        `;
        tbody.append(row);
    });

    $("#office-holders-count").text(holders.length);
}

function fetchOfficeOrganisation(officeId) {
    $.ajax({
        url: `/kg/office/${officeId}/organisation`,
        type: 'GET',
        success: function(organisations) {
            if (organisations.length > 0) {
                populateOrganisationInfo(organisations[0]);
                $("#office-organisation-section").show();
            }
        },
        error: function(xhr, status, error) {
            console.error("Error fetching office organisation: ", error);
        }
    });
}

function populateOrganisationInfo(org) {
    const orgName = org.name || 'Unknown Organisation';
    const orgUri = org.org || '';

    const orgLink = `<a href="${createRedirectLink(orgUri)}" class="text-decoration-none">${orgName}</a>`;
    $("#office-organisation-name").html(orgLink);
}
