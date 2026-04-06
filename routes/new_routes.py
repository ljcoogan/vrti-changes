from typing import Any, Dict, List, Optional, cast
from urllib.parse import quote

from flask import Blueprint, jsonify, request
from pydantic import BaseModel, ValidationError
from SPARQLWrapper import JSON, SPARQLWrapper

from config_files import main_config
from config_files import new_sparql_queries as sparql_queries

# Create Blueprint
kg_bp = Blueprint('kg', __name__)

# Pydantic Models
class Person(BaseModel):
    person: str
    name: str
    gender: Optional[str] = None
    birthDate: Optional[str] = None
    deathDate: Optional[str] = None
    vrtiId: Optional[str] = None

class Office(BaseModel):
    office: str
    name: str
    founded: Optional[str] = None
    dissolved: Optional[str] = None

class Organisation(BaseModel):
    org: str
    name: str
    founded: Optional[str] = None
    dissolved: Optional[str] = None

# Helper functions
def flatten_sparql_result(binding: Dict[str, Any]) -> Dict[str, Any]:
    """
    Flattens a Single SPARQL result binding.
    Example Input:
      {'person': {'type': 'uri', 'value': '...'}, 'name': {'type': 'literal', 'value': 'Liam'}}
    Example Output:
      {'person': '...', 'name': 'Liam'}
    """
    return {k: v['value'] for k, v in binding.items()}

def execute_sparql_query(query: str, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
    """
    Executes a SPARQL query against the configured endpoint.
    """
    sparql_endpoint = main_config.config.get("sparql_endpoint")
    if not sparql_endpoint:
        raise RuntimeError("SPARQL ENDPOINT NOT DEFINIED")

    sparql = SPARQLWrapper(sparql_endpoint)
    sparql.setQuery(query)
    sparql.setMethod("POST")
    sparql.setReturnFormat(JSON)
    try:
        results = cast(Dict[str, Any], sparql.query().convert())
        return results["results"]["bindings"]
    except Exception as e:
        print(f"SPARQL execution error: {e}")
        print(f"Query: {query}")
        return []

def search_kg(category: str, search_term: Optional[str], limit: int, offset: int,
              gender: Optional[str] = None, birth_year: Optional[str] = None,
              death_year: Optional[str] = None, founded_year: Optional[str] = None,
              dissolved_year: Optional[str] = None, order_by: Optional[str] = None,
              order_sort: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Helper function to search the Knowledge Graph for a specific category.
    """
    # Build filter clauses
    gender_filter = ""
    birth_year_filter = ""
    death_year_filter = ""
    founded_year_filter = ""
    dissolved_year_filter = ""
    order_by_clause = ""

    if category == 'people':
        # Gender filter
        if gender:
            gender_filter = f'FILTER(?gender = "{gender}")'

        # Birth year filter
        if birth_year:
            birth_year_filter = f'FILTER(YEAR(?birthDate) >= {birth_year})'

        # Death year filter
        if death_year:
            death_year_filter = f'FILTER(YEAR(?deathDate) <= {death_year})'

        # Order by clause
        if order_by and order_sort:
            order_direction = "DESC" if order_sort.upper() == "ASC" else "ASC"
            order_by_clause = f'ORDER BY {order_direction}(?{order_by})'

        if search_term:
            # Split search term into individual words so "James Butler" matches "Butler_James"
            words = search_term.strip().split()
            contains_clauses = " && ".join(
                f'CONTAINS(LCASE(?name), LCASE("{word}"))' for word in words
            )
            name_filter = f"FILTER({contains_clauses})"

            query = sparql_queries.SEARCH_PEOPLE_QUERY.format(
                name_filter=name_filter,
                gender_filter=gender_filter,
                birth_year_filter=birth_year_filter,
                death_year_filter=death_year_filter,
                order_by=order_by_clause,
                limit=limit,
                offset=offset
            )
        else:
            query = sparql_queries.GET_ALL_PEOPLE_QUERY

    elif category == 'offices':
        # Founded year filter
        if founded_year:
            founded_year_filter = f'FILTER(YEAR(?founded) >= {founded_year})'

        # Dissolved year filter
        if dissolved_year:
            dissolved_year_filter = f'FILTER(YEAR(?dissolved) <= {dissolved_year})'

        # Order by clause for offices
        if order_by and order_sort:
            order_direction = "DESC" if order_sort.upper() == "ASC" else "ASC"
            order_by_clause = f'ORDER BY {order_direction}(?{order_by})'

        if search_term:
            query = sparql_queries.SEARCH_OFFICES_QUERY.format(
                search_term=search_term,
                founded_year_filter=founded_year_filter,
                dissolved_year_filter=dissolved_year_filter,
                order_by=order_by_clause,
                limit=limit,
                offset=offset
            )
        else:
            query = sparql_queries.GET_ALL_OFFICES_QUERY

    elif category == 'organisations':
        # Founded year filter
        if founded_year:
            founded_year_filter = f'FILTER(YEAR(?founded) >= {founded_year})'

        # Dissolved year filter
        if dissolved_year:
            dissolved_year_filter = f'FILTER(YEAR(?dissolved) <= {dissolved_year})'

        # Order by clause for organisations
        if order_by and order_sort:
            order_direction = "DESC" if order_sort.upper() == "ASC" else "ASC"
            order_by_clause = f'ORDER BY {order_direction}(?{order_by})'

        if search_term:
            query = sparql_queries.SEARCH_ORGANISATIONS_QUERY.format(
                search_term=search_term,
                founded_year_filter=founded_year_filter,
                dissolved_year_filter=dissolved_year_filter,
                order_by=order_by_clause,
                limit=limit,
                offset=offset
            )
        else:
            query = sparql_queries.GET_ALL_ORGANISATIONS_QUERY
    else:
        return []

    return execute_sparql_query(query, limit, offset)

# Routes
@kg_bp.route('/people', methods=['GET'])
def get_people():
    """Returns a list of people from the Knowledge Graph."""
    limit = int(request.args.get('limit', 100))
    offset = int(request.args.get('offset', 0))
    search = request.args.get('q')
    gender = request.args.get('gender')
    birth_year = request.args.get('birthYear')
    death_year = request.args.get('deathYear')
    order_by = request.args.get('orderBy')
    order_sort = request.args.get('orderSort')

    raw_bindings = search_kg('people', search, limit, offset, gender, birth_year, death_year, order_by, order_sort)

    data = []
    for binding in raw_bindings:
        flat_data = flatten_sparql_result(binding)
        try:
            person = Person(**flat_data)
            data.append(person.model_dump())
        except ValidationError as e:
            # Log specific validation error but don't crash the request
            print(f"Validation error processing person: {e}")
            continue

    return jsonify(data)

@kg_bp.route('/offices', methods=['GET'])
def get_offices():
    """Returns a list of offices from the Knowledge Graph."""
    limit = int(request.args.get('limit', 100))
    offset = int(request.args.get('offset', 0))
    search = request.args.get('q')
    founded_year = request.args.get('foundedYear')
    dissolved_year = request.args.get('dissolvedYear')
    order_by = request.args.get('orderBy')
    order_sort = request.args.get('orderSort')

    raw_bindings = search_kg('offices', search, limit, offset, None, None, None, founded_year, dissolved_year, order_by, order_sort)

    data = []
    for binding in raw_bindings:
        flat_data = flatten_sparql_result(binding)
        try:
            office = Office(**flat_data)
            data.append(office.model_dump())
        except ValidationError as e:
            print(f"Validation error processing office: {e}")
            continue

    return jsonify(data)

@kg_bp.route('/organisations', methods=['GET'])
def get_organisations():
    """Returns a list of organisations from the Knowledge Graph."""
    limit = int(request.args.get('limit', 100))
    offset = int(request.args.get('offset', 0))
    search = request.args.get('q')
    founded_year = request.args.get('foundedYear')
    dissolved_year = request.args.get('dissolvedYear')
    order_by = request.args.get('orderBy')
    order_sort = request.args.get('orderSort')

    raw_bindings = search_kg('organisations', search, limit, offset, None, None, None, founded_year, dissolved_year, order_by, order_sort)

    data = []
    for binding in raw_bindings:
        flat_data = flatten_sparql_result(binding)
        try:
            org = Organisation(**flat_data)
            data.append(org.model_dump())
        except ValidationError as e:
            print(f"Validation error processing organisation: {e}")
            continue

    return jsonify(data)

# Relationship Endpoints
@kg_bp.route('/person/<path:person_id>/offices', methods=['GET'])
def get_person_offices(person_id):
    """Returns offices held by a specific person."""
    person_uri = f"https://kg.virtualtreasury.ie/person/{quote(person_id, safe='/')}"
    query = sparql_queries.GET_PERSON_OFFICES_QUERY.format(person_uri=person_uri)
    raw_bindings = execute_sparql_query(query)

    data = []
    for binding in raw_bindings:
        flat_data = flatten_sparql_result(binding)
        data.append(flat_data)

    return jsonify(data)

@kg_bp.route('/office/<path:office_id>/holders', methods=['GET'])
def get_office_holders(office_id):
    """Returns people who held a specific office."""
    office_numeric_id = office_id.split('/')[-1]
    query = sparql_queries.GET_OFFICE_HOLDERS_QUERY.format(office_numeric_id=office_numeric_id)
    raw_bindings = execute_sparql_query(query)

    data = []
    for binding in raw_bindings:
        flat_data = flatten_sparql_result(binding)
        data.append(flat_data)

    return jsonify(data)

@kg_bp.route('/office/<path:office_id>/organisation', methods=['GET'])
def get_office_organisation(office_id):
    """Returns the organisation for a specific office."""
    office_uri = f"https://kg.virtualtreasury.ie/office/{quote(office_id, safe='/')}"
    query = sparql_queries.GET_OFFICE_ORGANISATION_QUERY.format(office_uri=office_uri)
    raw_bindings = execute_sparql_query(query)

    data = []
    for binding in raw_bindings:
        flat_data = flatten_sparql_result(binding)
        data.append(flat_data)

    return jsonify(data)

@kg_bp.route('/organisation/<path:org_id>/offices', methods=['GET'])
def get_organisation_offices(org_id):
    """Returns offices for a specific organisation."""
    org_uri = f"https://kg.virtualtreasury.ie/org/{quote(org_id, safe='/')}"
    query = sparql_queries.GET_ORGANISATION_OFFICES_QUERY.format(org_uri=org_uri)
    raw_bindings = execute_sparql_query(query)

    data = []
    for binding in raw_bindings:
        flat_data = flatten_sparql_result(binding)
        data.append(flat_data)

    return jsonify(data)


@kg_bp.route('/organisation/<path:org_id>/hierarchy', methods=['GET'])
def get_organisation_hierarchy(org_id):
    """Returns a nested hierarchy of offices and their holders for an organisation.

    Returns JSON: [{ office, name, holders: [{ person, name, startDate, endDate }] }]
    """
    org_uri = f"https://kg.virtualtreasury.ie/org/{quote(org_id, safe='/')}"
    query = sparql_queries.GET_ORGANISATION_HIERARCHY_QUERY.format(org_uri=org_uri)
    raw_bindings = execute_sparql_query(query, limit=5000)

    # Group results by office URI
    offices_map: Dict[str, dict] = {}
    for binding in raw_bindings:
        flat = flatten_sparql_result(binding)
        office_uri = flat.get('office', '')
        office_name = flat.get('officeName', '')

        if office_uri not in offices_map:
            offices_map[office_uri] = {
                'office': office_uri,
                'name': office_name,
                'holders': []
            }

        person_uri = flat.get('person')
        if person_uri:
            start_date = flat.get('startDate', '')
            end_date = flat.get('endDate', '')
            floruit_date = flat.get('floruitDate', '')
            estimated = False

            # If no start date, fall back to floruit date and mark as estimated
            if not start_date and floruit_date:
                start_date = floruit_date
                estimated = True

            occupation_title = flat.get('occupationTitle', '')

            holder_key = (person_uri, start_date, end_date)
            existing = {(h['person'], h['startDate'], h['endDate']) for h in offices_map[office_uri]['holders']}
            if holder_key not in existing:
                offices_map[office_uri]['holders'].append({
                    'person': person_uri,
                    'name': flat.get('personName', ''),
                    'startDate': start_date,
                    'endDate': end_date,
                    'title': occupation_title,
                    'estimated': estimated
                })

    # Collect holders missing occupation titles and batch-query the KG
    missing_pairs: set = set()
    for office_data in offices_map.values():
        for holder in office_data['holders']:
            if not holder['title']:
                missing_pairs.add((holder['person'], office_data['office']))

    if missing_pairs:
        values_clause = " ".join(
            f"(<{person}> <{office}>)" for person, office in missing_pairs
        )
        title_query = sparql_queries.GET_OFFICEHOLDER_TITLES_QUERY.format(
            values=values_clause
        )
        title_bindings = execute_sparql_query(title_query, limit=5000)

        # Build a lookup of (person_uri, office_uri) -> title
        title_map: Dict[tuple, str] = {}
        for b in title_bindings:
            flat_b = flatten_sparql_result(b)
            key = (flat_b.get('person', ''), flat_b.get('office', ''))
            if key not in title_map:
                title_map[key] = flat_b.get('occupationTitle', '')

        # Fill missing titles
        for office_data in offices_map.values():
            for holder in office_data['holders']:
                if not holder['title']:
                    holder['title'] = title_map.get(
                        (holder['person'], office_data['office']), ''
                    )

    offices = sorted(offices_map.values(), key=lambda o: o['name'])
    return jsonify(offices)
