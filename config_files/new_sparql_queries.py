GET_ALL_PEOPLE_QUERY = """
PREFIX cidoc: <http://erlangen-crm.org/current/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT DISTINCT ?person ?name ?gender ?birthDate ?deathDate ?vrtiId
WHERE {
  ?person a cidoc:E21_Person ;
          rdfs:label ?name .
  
  OPTIONAL { 
      ?person cidoc:P2_has_type ?genderUri .
      FILTER(STRSTARTS(STR(?genderUri), "https://www.w3id.org/virtual-treasury/ontology#"))
      BIND(STRAFTER(STR(?genderUri), "#") AS ?gender)
  }

  OPTIONAL {
      ?floruit cidoc:P11_had_participant ?person ;
               a cidoc:E5_Event ;
               cidoc:P4_has_time-span ?timeSpan .
      ?timeSpan cidoc:P82a_begin_of_the_begin ?birthDate ;
                cidoc:P82b_end_of_the_end ?deathDate .
  }
}
"""

GET_ALL_OFFICES_QUERY = """
PREFIX cidoc: <http://erlangen-crm.org/current/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX vrti: <https://www.w3id.org/virtual-treasury/ontology#>

SELECT DISTINCT ?office ?name ?founded ?dissolved
WHERE {
  ?office a cidoc:E39_Actor ;
          cidoc:P2_has_type vrti:Office ;
          cidoc:P1_is_identified_by ?nameApp .

  ?nameApp cidoc:P2_has_type vrti:Name ;
           rdfs:label ?name .

  OPTIONAL {
      ?created cidoc:P94_has_created ?office ;
               cidoc:P4_has_time-span ?createdTs .
      ?createdTs cidoc:P82a_begin_of_the_begin ?founded .
  }
  
  OPTIONAL {
      ?dissolvedEvent cidoc:P93_took_out_of_existence ?office ;
               cidoc:P4_has_time-span ?dissolvedTs .
      ?dissolvedTs cidoc:P82a_begin_of_the_begin ?dissolved .
  }
}
"""

GET_ALL_ORGANISATIONS_QUERY = """
PREFIX cidoc: <http://erlangen-crm.org/current/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX vrti: <https://www.w3id.org/virtual-treasury/ontology#>

SELECT DISTINCT ?org ?name ?founded ?dissolved
WHERE {
  ?org a cidoc:E74_Group ;
       cidoc:P2_has_type vrti:Organisation ;
       cidoc:P1_is_identified_by ?nameApp .
       
  ?nameApp rdfs:label ?name .
       

  OPTIONAL {
      ?created cidoc:P94_has_created ?org ;
               cidoc:P4_has_time-span ?createdTs .
      ?createdTs cidoc:P82a_begin_of_the_begin ?founded .
  }
  
  OPTIONAL {
      ?dissolvedEvent cidoc:P93_took_out_of_existence ?org ;
               cidoc:P4_has_time-span ?dissolvedTs .
      ?dissolvedTs cidoc:P82a_begin_of_the_begin ?dissolved .
  }
}
"""

SEARCH_PEOPLE_QUERY = """
PREFIX cidoc: <http://erlangen-crm.org/current/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT DISTINCT ?person ?name ?gender ?birthDate ?deathDate ?vrtiId
WHERE {{
  ?person a cidoc:E21_Person ;
          rdfs:label ?name .

  {name_filter}

  OPTIONAL {{
      ?person cidoc:P2_has_type ?genderUri .
      FILTER(STRSTARTS(STR(?genderUri), "https://www.w3id.org/virtual-treasury/ontology#"))

      BIND(STRAFTER(STR(?genderUri), "#") AS ?gender)
  }}

  OPTIONAL {{
      ?floruit cidoc:P11_had_participant ?person ;
               a cidoc:E5_Event ;
               cidoc:P4_has_time-span ?timeSpan .
      ?timeSpan cidoc:P82a_begin_of_the_begin ?birthDate ;
                cidoc:P82b_end_of_the_end ?deathDate .
  }}

  {gender_filter}
  {birth_year_filter}
  {death_year_filter}
}}
{order_by}
LIMIT {limit}
OFFSET {offset}
"""

SEARCH_OFFICES_QUERY = """
PREFIX cidoc: <http://erlangen-crm.org/current/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX vrti: <https://www.w3id.org/virtual-treasury/ontology#>

SELECT DISTINCT ?office ?name ?founded ?dissolved
WHERE {{
  ?office a cidoc:E39_Actor ;
          cidoc:P2_has_type vrti:Office ;
          cidoc:P1_is_identified_by ?nameApp .

  ?nameApp cidoc:P2_has_type vrti:Name ;
           rdfs:label ?name .

  FILTER(CONTAINS(LCASE(?name), LCASE("{search_term}")))

  OPTIONAL {{
      ?created cidoc:P94_has_created ?office ;
               cidoc:P4_has_time-span ?createdTs .
      ?createdTs cidoc:P82a_begin_of_the_begin ?founded .
  }}

  OPTIONAL {{
      ?dissolvedEvent cidoc:P93_took_out_of_existence ?office ;
               cidoc:P4_has_time-span ?dissolvedTs .
      ?dissolvedTs cidoc:P82a_begin_of_the_begin ?dissolved .
  }}

  {founded_year_filter}
  {dissolved_year_filter}
}}
{order_by}
LIMIT {limit}
OFFSET {offset}
"""

SEARCH_ORGANISATIONS_QUERY = """
PREFIX cidoc: <http://erlangen-crm.org/current/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX vrti: <https://www.w3id.org/virtual-treasury/ontology#>

SELECT DISTINCT ?org ?name ?founded ?dissolved
WHERE {{
  ?org a cidoc:E74_Group ;
       cidoc:P2_has_type vrti:Organisation ;
       cidoc:P1_is_identified_by ?nameApp .

  ?nameApp rdfs:label ?name .

  FILTER(CONTAINS(LCASE(?name), LCASE("{search_term}")))

  OPTIONAL {{
      ?created cidoc:P94_has_created ?org ;
               cidoc:P4_has_time-span ?createdTs .
      ?createdTs cidoc:P82a_begin_of_the_begin ?founded .
  }}

  OPTIONAL {{
      ?dissolvedEvent cidoc:P93_took_out_of_existence ?org ;
               cidoc:P4_has_time-span ?dissolvedTs .
      ?dissolvedTs cidoc:P82a_begin_of_the_begin ?dissolved .
  }}

  {founded_year_filter}
  {dissolved_year_filter}
}}
{order_by}
LIMIT {limit}
OFFSET {offset}
"""

# Relationship Queries
GET_PERSON_OFFICES_QUERY = """
PREFIX cidoc: <http://erlangen-crm.org/current/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX vocab: <https://www.w3id.org/virtual-treasury/vocabulary#>
PREFIX vrti: <https://www.w3id.org/virtual-treasury/ontology#>

SELECT DISTINCT ?office ?name ?startDate ?endDate
WHERE {{
  ?officeholding a cidoc:E7_Activity ;
                 cidoc:P2_has_type vocab:Officeholding ;
                 cidoc:P14_carried_out_by <{person_uri}> .

  BIND(REPLACE(STR(?officeholding), "^.*/officeholding/[^/]+/([^/]+)/[^/]+$", "$1") AS ?officeNumericId)

  ?office a cidoc:E39_Actor ;
          cidoc:P2_has_type vrti:Office ;
          cidoc:P1_is_identified_by ?nameApp .
  ?nameApp cidoc:P2_has_type vrti:Name ;
           rdfs:label ?name .
  FILTER(STRENDS(STR(?office), CONCAT("/", ?officeNumericId)))

  OPTIONAL {{
      ?officeholding cidoc:P4_has_time-span ?timeSpan .
      ?timeSpan cidoc:P82a_begin_of_the_begin ?startDate .
  }}

  OPTIONAL {{
      ?officeholding cidoc:P4_has_time-span ?timeSpan .
      ?timeSpan cidoc:P82b_end_of_the_end ?endDate .
  }}
}}
ORDER BY ?startDate
"""

GET_OFFICE_HOLDERS_QUERY = """
PREFIX cidoc: <http://erlangen-crm.org/current/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX vocab: <https://www.w3id.org/virtual-treasury/vocabulary#>

SELECT DISTINCT ?person ?name ?startDate ?endDate
WHERE {{
  ?officeholding a cidoc:E7_Activity ;
                 cidoc:P2_has_type vocab:Officeholding ;
                 cidoc:P14_carried_out_by ?person .

  FILTER(CONTAINS(STR(?officeholding), "/{office_numeric_id}/"))

  ?person a cidoc:E21_Person ;
          cidoc:P1_is_identified_by ?nameApp .
  ?nameApp cidoc:P2_has_type vocab:Name ;
           rdfs:label ?name .

  OPTIONAL {{
      ?officeholding cidoc:P4_has_time-span ?timeSpan .
      ?timeSpan cidoc:P82a_begin_of_the_begin ?startDate .
      BIND(
        IF(CONTAINS(STR(?startDate), "/"),
           CONCAT(SUBSTR(STR(?startDate), 7, 4), SUBSTR(STR(?startDate), 4, 2), SUBSTR(STR(?startDate), 1, 2)),
           STR(?startDate))
        AS ?sortDate)
  }}

  OPTIONAL {{
      ?officeholding cidoc:P4_has_time-span ?timeSpan .
      ?timeSpan cidoc:P82b_end_of_the_end ?endDate .
  }}
}}
ORDER BY DESC(BOUND(?sortDate)) ?sortDate
"""

GET_OFFICE_ORGANISATION_QUERY = """
PREFIX cidoc: <http://erlangen-crm.org/current/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX vrti: <https://www.w3id.org/virtual-treasury/ontology#>

SELECT DISTINCT ?org ?name
WHERE {{
  <{office_uri}> cidoc:P107i_is_current_or_former_member_of ?org .

  ?org a cidoc:E74_Group ;
       cidoc:P1_is_identified_by ?nameApp .
  ?nameApp rdfs:label ?name .
}}
"""

GET_ORGANISATION_OFFICES_QUERY = """
PREFIX cidoc: <http://erlangen-crm.org/current/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX vrti: <https://www.w3id.org/virtual-treasury/ontology#>

SELECT DISTINCT ?office ?name ?founded ?dissolved
WHERE {{
  ?office cidoc:P107i_is_current_or_former_member_of <{org_uri}> .

  ?office a cidoc:E39_Actor ;
          cidoc:P2_has_type vrti:Office ;
          cidoc:P1_is_identified_by ?nameApp .
  ?nameApp cidoc:P2_has_type vrti:Name ;
           rdfs:label ?name .

  OPTIONAL {{
      ?created cidoc:P94_has_created ?office ;
               cidoc:P4_has_time-span ?createdTs .
      ?createdTs cidoc:P82a_begin_of_the_begin ?founded .
  }}

  OPTIONAL {{
      ?dissolvedEvent cidoc:P93_took_out_of_existence ?office ;
               cidoc:P4_has_time-span ?dissolvedTs .
      ?dissolvedTs cidoc:P82a_begin_of_the_begin ?dissolved .
  }}
}}
ORDER BY ?name
"""

# Hierarchy query: all offices for an organisation, together with their holders
GET_ORGANISATION_HIERARCHY_QUERY = """
PREFIX cidoc: <http://erlangen-crm.org/current/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX vocab: <https://www.w3id.org/virtual-treasury/vocabulary#>
PREFIX vrti: <https://www.w3id.org/virtual-treasury/ontology#>

SELECT DISTINCT ?office ?officeName ?person ?personName ?startDate ?endDate ?occupationTitle ?floruitDate
WHERE {{
  ?office cidoc:P107i_is_current_or_former_member_of <{org_uri}> .
  ?office a cidoc:E39_Actor ;
          cidoc:P2_has_type vrti:Office ;
          cidoc:P1_is_identified_by ?officeNameApp .
  ?officeNameApp cidoc:P2_has_type vrti:Name ;
                 rdfs:label ?officeName .

  OPTIONAL {{
    ?officeholding a cidoc:E7_Activity ;
                   cidoc:P2_has_type vocab:Officeholding ;
                   cidoc:P14_carried_out_by ?person .
    FILTER(CONTAINS(STR(?officeholding), REPLACE(STR(?office), "^.*/", "")))

    ?person a cidoc:E21_Person ;
            cidoc:P1_is_identified_by ?personNameApp .
    ?personNameApp cidoc:P2_has_type vocab:Name ;
                   rdfs:label ?personName .

    OPTIONAL {{
        ?officeholding cidoc:P4_has_time-span ?ts .
        ?ts cidoc:P82a_begin_of_the_begin ?startDate .
    }}
    OPTIONAL {{
        ?officeholding cidoc:P4_has_time-span ?ts2 .
        ?ts2 cidoc:P82b_end_of_the_end ?endDate .
    }}
    OPTIONAL {{
        ?officeholding vocab:occupationTitle ?occupationTitle .
    }}
    OPTIONAL {{
        ?floruitEvent cidoc:P11_had_participant ?person ;
                      cidoc:P2_has_type vocab:Floruit ;
                      cidoc:P4_has_time-span ?floruitTs .
        ?floruitTs cidoc:P81a_end_of_the_begin ?floruitDate .
    }}
  }}
}}
ORDER BY ?officeName ?startDate
"""

# Fetch occupation titles from the KG for specific person+office pairs.
GET_OFFICEHOLDER_TITLES_QUERY = """
PREFIX cidoc: <http://erlangen-crm.org/current/>
PREFIX vocab: <https://www.w3id.org/virtual-treasury/vocabulary#>

SELECT DISTINCT ?person ?office ?occupationTitle
WHERE {{
  VALUES (?person ?office) {{ {values} }}

  ?officeholding a cidoc:E7_Activity ;
                 cidoc:P2_has_type vocab:Officeholding ;
                 cidoc:P14_carried_out_by ?person ;
                 vocab:occupationTitle ?occupationTitle .
  FILTER(CONTAINS(STR(?officeholding), REPLACE(STR(?office), "^.*/", "")))
}}
"""

# Query configuration for entity detail pages
query_config = {
    "organisation_query": {
        "uri_component": ["/organisation/", "/org/"],
        "table_structure": {
            "name": "Name",
            "Dates": [
                {"label": "Founded", "sparql_var": "DisplayFounded"},
                {"label": "Dissolved", "sparql_var": "DisplayDissolved"}
            ],
            "Notes": [
                {"label": "Note", "sparql_var": "Note"}
            ],
            "External links": [
                {"label": "Wikidata Page", "sparql_var": "WikidataPage"}
            ]
        },
        "query": """
PREFIX crm: <http://erlangen-crm.org/current/>
PREFIX vrti: <https://www.w3id.org/virtual-treasury/ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX prov: <http://www.w3.org/ns/prov#>

SELECT DISTINCT *
WHERE {
  VALUES ?Organisation { <{{resource_uri}}> }

  ?Organisation a crm:E74_Group ;
                crm:P2_has_type vrti:Organisation ;
                crm:P1_is_identified_by ?NameResource .

  ?NameResource rdfs:label ?Name .

  OPTIONAL { ?Organisation owl:sameAs ?WikidataPage }

  OPTIONAL { ?Organisation crm:P3_has_note ?Note }

  OPTIONAL {
    ?NameResource crm:P1_is_identified_by ?SynonymResource .
    ?SynonymResource crm:P2_has_type vrti:NameVariant ;
                     rdfs:label ?SynonymLabel .
  }

  OPTIONAL {
    ?Contributor prov:contributedTo ?Organisation ;
                 rdfs:label ?ContributorLabel .
  }

  OPTIONAL {
     ?CreationEvent a crm:E65_Creation ;
                   crm:P94_has_created ?Organisation .

    OPTIONAL {
      ?CreationEvent crm:P4_has_time-span ?CreationDateResource .
      ?CreationDateResource crm:P82b_end_of_the_end ?FoundedUpper;
                            crm:P81a_end_of_the_begin ?FoundedLower .

      BIND(CONCAT(STR(DAY(?FoundedLower)), "-", STR(MONTH(?FoundedLower)), "-", STR(YEAR(?FoundedLower))) AS ?DisplayFoundedLower)
      BIND(CONCAT(STR(DAY(?FoundedUpper)), "-", STR(MONTH(?FoundedUpper)), "-", STR(YEAR(?FoundedUpper))) AS ?DisplayFoundedUpper)

      BIND(
        IF(
          BOUND(?DisplayFoundedLower) && BOUND(?DisplayFoundedUpper),
          IF(
            ?DisplayFoundedLower = ?DisplayFoundedUpper,
            ?DisplayFoundedLower,
            CONCAT(?DisplayFoundedLower, "  -  ", ?DisplayFoundedUpper)
          ),
          IF(
            BOUND(?DisplayFoundedLower),
            ?DisplayFoundedLower,
            IF(
              BOUND(?DisplayFoundedUpper),
              ?DisplayFoundedUpper,
              ""
            )
          )
        ) AS ?DisplayFounded
      )

      BIND(YEAR(?FoundedLower) AS ?FoundedLowerYear)
      BIND(YEAR(?FoundedUpper) AS ?FoundedUpperYear)
    }
  }

  OPTIONAL {
    ?DissolutionEvent a crm:E68_Dissolution ;
                      crm:P93_took_out_of_existence ?Organisation .

    OPTIONAL {
      ?DissolutionEvent crm:P4_has_time-span ?DissolutionDateResource .
      ?DissolutionDateResource crm:P82b_end_of_the_end ?DissolvedUpper;
                               crm:P81a_end_of_the_begin ?DissolvedLower .

      BIND(CONCAT(STR(DAY(?DissolvedLower)), "-", STR(MONTH(?DissolvedLower)), "-", STR(YEAR(?DissolvedLower))) AS ?DisplayDissolvedLower)
      BIND(CONCAT(STR(DAY(?DissolvedUpper)), "-", STR(MONTH(?DissolvedUpper)), "-", STR(YEAR(?DissolvedUpper))) AS ?DisplayDissolvedUpper)

      BIND(
        IF(
          BOUND(?DisplayDissolvedLower) && BOUND(?DisplayDissolvedUpper),
          IF(
            ?DisplayDissolvedLower = ?DisplayDissolvedUpper,
            ?DisplayDissolvedLower,
            CONCAT(?DisplayDissolvedLower, "  -  ", ?DisplayDissolvedUpper)
          ),
          IF(
            BOUND(?DisplayDissolvedLower),
            ?DisplayDissolvedLower,
            IF(
              BOUND(?DisplayDissolvedUpper),
              ?DisplayDissolvedUpper,
              ""
            )
          )
        ) AS ?DisplayDissolved
      )

      BIND(YEAR(?DissolvedLower) AS ?DissolvedLowerYear)
      BIND(YEAR(?DissolvedUpper) AS ?DissolvedUpperYear)
    }
  }
}
"""
    },
    "office_query": {
        "uri_component": ["/office/"],
        "table_structure": {
            "name": "Name",
            "Dates": [
                {"label": "Founded", "sparql_var": "DisplayFounded"},
                {"label": "Dissolved", "sparql_var": "DisplayDissolved"}
            ],
            "Relationships": [
                {"label": "Part of Organisation", "sparql_var": "ParentOrganisation"}
            ],
            "Notes": [
                {"label": "Note", "sparql_var": "Note"}
            ],
            "External links": [
                {"label": "Wikidata Page", "sparql_var": "WikidataPage"}
            ]
        },
        "query": """
PREFIX crm: <http://erlangen-crm.org/current/>
PREFIX vrti: <https://www.w3id.org/virtual-treasury/ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX prov: <http://www.w3.org/ns/prov#>
PREFIX cidoc: <http://erlangen-crm.org/current/>

SELECT DISTINCT *
WHERE {
  VALUES ?Office { <{{resource_uri}}> }

  ?Office a crm:E39_Actor ;
          crm:P2_has_type vrti:Office ;
          crm:P1_is_identified_by ?NameResource .

  ?NameResource crm:P2_has_type vrti:Name ;
                rdfs:label ?Name .

  OPTIONAL { ?Office owl:sameAs ?WikidataPage }

  OPTIONAL { ?Office crm:P3_has_note ?Note }

  OPTIONAL {
    ?NameResource crm:P1_is_identified_by ?SynonymResource .
    ?SynonymResource crm:P2_has_type vrti:NameVariant ;
                     rdfs:label ?SynonymLabel .
  }

  OPTIONAL {
    ?Office cidoc:P107i_is_current_or_former_member_of ?ParentOrgResource .
    ?ParentOrgResource a crm:E74_Group ;
                       crm:P1_is_identified_by ?ParentOrgNameResource .
    ?ParentOrgNameResource rdfs:label ?ParentOrgName .
    BIND(CONCAT(STR(?ParentOrgResource), ";", ?ParentOrgName) AS ?ParentOrganisation)
  }

  OPTIONAL {
    ?Contributor prov:contributedTo ?Office ;
                 rdfs:label ?ContributorLabel .
  }

  OPTIONAL {
    ?CreationEvent a crm:E65_Creation ;
                   crm:P94_has_created ?Office .

    OPTIONAL {
      ?CreationEvent crm:P4_has_time-span ?CreationDateResource .
      ?CreationDateResource crm:P82b_end_of_the_end ?FoundedUpper;
                            crm:P81a_end_of_the_begin ?FoundedLower .

      BIND(CONCAT(STR(DAY(?FoundedLower)), "-", STR(MONTH(?FoundedLower)), "-", STR(YEAR(?FoundedLower))) AS ?DisplayFoundedLower)
      BIND(CONCAT(STR(DAY(?FoundedUpper)), "-", STR(MONTH(?FoundedUpper)), "-", STR(YEAR(?FoundedUpper))) AS ?DisplayFoundedUpper)

      BIND(
        IF(
          BOUND(?DisplayFoundedLower) && BOUND(?DisplayFoundedUpper),
          IF(
            ?DisplayFoundedLower = ?DisplayFoundedUpper,
            ?DisplayFoundedLower,
            CONCAT(?DisplayFoundedLower, "  -  ", ?DisplayFoundedUpper)
          ),
          IF(
            BOUND(?DisplayFoundedLower),
            ?DisplayFoundedLower,
            IF(
              BOUND(?DisplayFoundedUpper),
              ?DisplayFoundedUpper,
              ""
            )
          )
        ) AS ?DisplayFounded
      )

      BIND(YEAR(?FoundedLower) AS ?FoundedLowerYear)
      BIND(YEAR(?FoundedUpper) AS ?FoundedUpperYear)
    }
  }

  OPTIONAL {
    ?DissolutionEvent a crm:E68_Dissolution ;
                      crm:P93_took_out_of_existence ?Office .

    OPTIONAL {
      ?DissolutionEvent crm:P4_has_time-span ?DissolutionDateResource .
      ?DissolutionDateResource crm:P82b_end_of_the_end ?DissolvedUpper;
                               crm:P81a_end_of_the_begin ?DissolvedLower .

      BIND(CONCAT(STR(DAY(?DissolvedLower)), "-", STR(MONTH(?DissolvedLower)), "-", STR(YEAR(?DissolvedLower))) AS ?DisplayDissolvedLower)
      BIND(CONCAT(STR(DAY(?DissolvedUpper)), "-", STR(MONTH(?DissolvedUpper)), "-", STR(YEAR(?DissolvedUpper))) AS ?DisplayDissolvedUpper)

      BIND(
        IF(
          BOUND(?DisplayDissolvedLower) && BOUND(?DisplayDissolvedUpper),
          IF(
            ?DisplayDissolvedLower = ?DisplayDissolvedUpper,
            ?DisplayDissolvedLower,
            CONCAT(?DisplayDissolvedLower, "  -  ", ?DisplayDissolvedUpper)
          ),
          IF(
            BOUND(?DisplayDissolvedLower),
            ?DisplayDissolvedLower,
            IF(
              BOUND(?DisplayDissolvedUpper),
              ?DisplayDissolvedUpper,
              ""
            )
          )
        ) AS ?DisplayDissolved
      )

      BIND(YEAR(?DissolvedLower) AS ?DissolvedLowerYear)
      BIND(YEAR(?DissolvedUpper) AS ?DissolvedUpperYear)
    }
  }
}
"""
    },
    "event_query": {
        "uri_component": ["/event/"],
        "table_structure": {
            "name": "Name",
            "Dates": [
                {"label": "Event Date", "sparql_var": "DisplayEventDate"}
            ],
            "Places": [
                {"label": "Event Location", "sparql_var": "EventPlace"}
            ],
            "External links": [
                {"label": "Wikidata Page", "sparql_var": "WikidataPage"}
            ]
        },
        "query": """
PREFIX crm: <http://erlangen-crm.org/current/>
PREFIX vrti: <https://www.w3id.org/virtual-treasury/ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX prov: <http://www.w3.org/ns/prov#>

SELECT DISTINCT *
WHERE {
  VALUES ?Event { <{{resource_uri}}> }

  ?Event a crm:E5_Event ;
         crm:P1_is_identified_by ?NameResource .

  ?NameResource rdfs:label ?Name .

  OPTIONAL { ?Event owl:sameAs ?WikidataPage }

  OPTIONAL {
    ?Contributor prov:contributedTo ?Event ;
                 rdfs:label ?ContributorLabel .
  }

  OPTIONAL {
    ?Event crm:P4_has_time-span ?EventDateResource .
    ?EventDateResource crm:P82b_end_of_the_end ?EventDateUpper;
                       crm:P81a_end_of_the_begin ?EventDateLower .

    BIND(CONCAT(STR(DAY(?EventDateLower)), "-", STR(MONTH(?EventDateLower)), "-", STR(YEAR(?EventDateLower))) AS ?DisplayEventDateLower)
    BIND(CONCAT(STR(DAY(?EventDateUpper)), "-", STR(MONTH(?EventDateUpper)), "-", STR(YEAR(?EventDateUpper))) AS ?DisplayEventDateUpper)

    BIND(
      IF(
        BOUND(?DisplayEventDateLower) && BOUND(?DisplayEventDateUpper),
        IF(
          ?DisplayEventDateLower = ?DisplayEventDateUpper,
          ?DisplayEventDateLower,
          CONCAT(?DisplayEventDateLower, "  -  ", ?DisplayEventDateUpper)
        ),
        IF(
          BOUND(?DisplayEventDateLower),
          ?DisplayEventDateLower,
          IF(
            BOUND(?DisplayEventDateUpper),
            ?DisplayEventDateUpper,
            ""
          )
        )
      ) AS ?DisplayEventDate
    )

    BIND(YEAR(?EventDateLower) AS ?EventDateLowerYear)
    BIND(YEAR(?EventDateUpper) AS ?EventDateUpperYear)
  }

  OPTIONAL {
    ?Event crm:P7_took_place_at ?EventPlaceResource .
    ?EventPlaceResource rdfs:label ?EventPlaceLabel .
    FILTER(LANG(?EventPlaceLabel) = "en" || LANG(?EventPlaceLabel) = "")
    BIND(CONCAT(STR(?EventPlaceResource), ";", ?EventPlaceLabel) AS ?EventPlace)
  }
}
"""
    },
}
