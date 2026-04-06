$(document).ready(function() {
    $('#entity-info-accordion-1 .collapse').collapse('show');

    // Fetch offices for this organisation
    const resourceUri = $("#resource-uri").attr("data-uri");
    if (resourceUri) {
        // Handle both /organisation/ and /org/ URIs
        let orgId = resourceUri.replace("https://kg.virtualtreasury.ie/organisation/", "");
        orgId = orgId.replace("https://kg.virtualtreasury.ie/org/", "");
        fetchOrganisationOffices(orgId);
    }
});

function fetchOrganisationOffices(orgId) {
    $.ajax({
        url: `/kg/organisation/${orgId}/offices`,
        type: 'GET',
        success: function(offices) {
            if (offices.length > 0) {
                populateOrganisationOfficesTable(offices);
                $("#organisation-offices-section").show();
            }
        },
        error: function(xhr, status, error) {
            console.error("Error fetching organisation offices: ", error);
        }
    });
}

function populateOrganisationOfficesTable(offices) {
    const tbody = $("#tbl-organisation-offices tbody");
    tbody.empty();

    offices.forEach(function(office) {
        const officeName = office.name || 'Unknown Office';
        const officeUri = office.office || '';
        const founded = office.founded ? new Date(office.founded).getFullYear() : '';
        const dissolved = office.dissolved ? new Date(office.dissolved).getFullYear() : '';
        const dateRange = founded || dissolved ? `${founded || '?'} - ${dissolved || '?'}` : 'Unknown';

        const row = `
            <tr class="clickable-row" data-url="${officeUri}">
                <td><a href="${createRedirectLink(officeUri)}" class="text-decoration-none">${officeName}</a></td>
                <td>${dateRange}</td>
            </tr>
        `;
        tbody.append(row);
    });

    $("#organisation-offices-count").text(offices.length);
}
