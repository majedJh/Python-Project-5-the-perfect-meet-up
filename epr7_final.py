__author__ = "9078084, Aljajeh, 9039724, Hegny"
# Used ai just to provide testing data samples
# Whole logic made wihtout ai <3

import csv
import math


def load_data(path="meetup.csv"):
    """fetches the data from a csv file, returns a tuble of
    the students and places' candidates in the format:
    students: {name (str): {"lat": float, "lon": float, "time": (start (str), end (str))}}
    candidates: [(name (str), lat (float), lon (float), start(str), end(str))]"""

    with open(path, "r", encoding="utf-8", newline="") as csv_file:
        csv_reader = csv.reader(csv_file, delimiter=";")
        data = {"STUDENTS": {}, "CANDIDATES": []}
        active_section = None
        for i in csv_reader:
            if len(i) == 0:
                continue  # in case of whitespaces (reusability reasons), to avoid index errors
            if len(i) == 1:
                active_section = i[0]
                continue
            if active_section == "[STUDENTS]":
                student_name = i[0]
                student_lat = float(i[1])
                student_lon = float(i[2])
                student_time_start = i[3]
                student_time_end = i[4]
                data["STUDENTS"][student_name] = {
                    "lat": student_lat,
                    "lon": student_lon,
                    "time": (student_time_start, student_time_end),
                }
            if active_section == "[CANDIDATES]":
                cand_name = i[0]
                cand_lat = float(i[1])
                cand_lon = float(i[2])
                cand_start = i[3]
                cand_end = i[4]
                data["CANDIDATES"].append(
                    (cand_name, cand_lat, cand_lon, cand_start, cand_end)
                )

        return data["STUDENTS"], data["CANDIDATES"]


def distance(lat1, lon1, lat2, lon2, mode="air"):
    """calculates the distance between two given points
    using the Haversine Formula, returns the distance as a float"""

    lat1_in_radians = math.radians(lat1)
    lon1_in_radians = math.radians(lon1)
    lat2_in_radians = math.radians(lat2)
    lon2_in_radians = math.radians(lon2)

    lat_diffrence = lat2_in_radians - lat1_in_radians
    lon_diffrence = lon2_in_radians - lon1_in_radians

    a = (math.sin(lat_diffrence / 2)) ** 2 + math.cos(lat1_in_radians) * math.cos(
        lat2_in_radians
    ) * (math.sin(lon_diffrence / 2)) ** 2
    c = 2 * math.asin(math.sqrt(a))
    R_constant_in_km = 6371
    distance_value = R_constant_in_km * c

    return distance_value


def filter_by_time(candidates, students):
    """Removes the considered meeting places with unfitting opening times.
    Returns a list of the candidates, that are opened during the common time
    span, during which all students can meet.
    """

    # The latest starting time of any students' free time window is sought.
    latest_start = None
    for student in students:
        if latest_start is None:
            latest_start = students[student]["time"][0]
        elif students[student]["time"][0] > latest_start:
            latest_start = students[student]["time"][0]

    # The earliest ending time of any students' free time window is sought.
    earliest_end = None
    for student in students:
        if earliest_end is None:
            earliest_end = students[student]["time"][1]
        elif students[student]["time"][1] < earliest_end:
            earliest_end = students[student]["time"][1]

    # There are no fitting places, if there is no common time window of all
    # students.
    if earliest_end <= latest_start:
        return []

    good_candidates = []

    # All places, that open before the earliest ending time and the latest
    # starting time, are added to the list of fitting candidates.
    for place in candidates:
        if place[3] < earliest_end and place[4] > latest_start:
            good_candidates.append(place)

    return good_candidates


def find_min_sum(candidates, students):
    """Finds the place with the lowest sum of distances to all students."""

    if candidates == [] or len(students.keys()) == 0:
        return None

    distances = []

    # The sum of distances to all students for each place is stored in a list
    # as a tuple (place, distances_sum).
    for place in candidates:
        place_lat, place_lon = place[1], place[2]
        distances_sum = 0

        # The sum of distances to all students is calculated.
        for student in students:
            student_lat, student_lon = (
                students[student]["lat"],
                students[student]["lon"],
            )
            distances_sum += distance(place_lat, place_lon, student_lat, student_lon)

        distances.append((place, distances_sum))

    # The place with the lowest total distance is found.
    best_place = distances[0]
    for place in distances:
        if place[1] < best_place[1]:
            best_place = place

    return best_place[0]


def find_better(place_a, place_b, students):
    """Finds the more optimal of two places.
    The place, where the distance to the farthest student is lower, is
    considered more optimal.
    """

    # The distance to the farthest student is found for each place.
    max_a = max(
        distance(
            place_a[1], place_a[2], students[student]["lat"], students[student]["lon"]
        )
        for student in students
    )
    max_b = max(
        distance(
            place_b[1], place_b[2], students[student]["lat"], students[student]["lon"]
        )
        for student in students
    )
    if max_a <= max_b:
        return place_a
    else:
        return place_b


def find_optimal_recursive(candidates, students):
    """Finds the optimal meeting place for the students.
    The place, where the distance to the farthest student is lowest, is
    considered the most optimal.
    """

    if not candidates:
        return None

    if len(candidates) == 1:
        return candidates[0]

    if len(candidates) == 2:
        return find_better(candidates[0], candidates[1], students)

    else:
        # The left and right half of the list are searched seperately for the
        # most optimal student.
        mid = len(candidates) // 2
        left_half, right_half = candidates[:mid], candidates[mid:]
        return find_better(
            find_optimal_recursive(left_half, students),
            find_optimal_recursive(right_half, students),
            students,
        )


def build_point_placemark(name, lon, lat, style_id):
    """Helper function that takes a point's name, lon, lat and style id,
    then formats a single kml point placemark as an f string"""

    return f"""    <Placemark>
      <name>{name}</name>
      <styleUrl>#{style_id}</styleUrl>
      <Point>
        <coordinates>{lon},{lat},0</coordinates>
      </Point>
    </Placemark>"""


def build_points_placemarks(points, style_id):
    """Helper function that takes a list of points in the format
    (name, lon, lat) and a style id, returns all points as one kml f string"""

    return "\n".join(
        build_point_placemark(point[0], point[1], point[2], style_id)
        for point in points
    )


def build_route_placemark(start_lon, start_lat, end_lon, end_lat, name="Full Route"):
    """Helper function that takes start and end coordinates (lon, lat) and an
    optional name, returns a single kml route placemark as an f string"""

    start_cord = f"{start_lon},{start_lat},0"
    end_cord = f"{end_lon},{end_lat},0"

    return f"""    <Placemark>
      <name>{name}</name>
      <LineString>
        <coordinates>{start_cord} {end_cord}</coordinates>
      </LineString>
    </Placemark>"""


def build_routes_placemarks(points, target_lon, target_lat):
    """Helper function that takes a list of points in the format
    (name, lon, lat) and a target point (lon, lat), returns all routes to the
    target as one kml f string"""

    return "\n".join(
        build_route_placemark(point[1], point[2], target_lon, target_lat)
        for point in points
    )


def build_style(style_id, color_hex):
    """Helper function that takes a style id and an AABBGGRR hex color,
    returns a single kml icon style block as an f string"""

    return f"""    <Style id="{style_id}">
      <IconStyle>
        <color>{color_hex}</color>
        <Icon>
          <href>http://maps.google.com/mapfiles/kml/pushpin/wht-pushpin.png</href>
        </Icon>
      </IconStyle>
    </Style>"""


def build_styles_block(styles_list):
    """Helper function that takes a list of styles in the format
    (style_id, color_hex), returns all kml style blocks as one f string"""

    return "\n".join(build_style(style[0], style[1]) for style in styles_list)


def export_kml(filename, students, min_sum_candidate, minimax_candidate):
    """Exports the results in an kml file, formatted,
    styled and ready for map preview"""

    m_s_cand_name = min_sum_candidate[0]
    m_s_cand_lat = min_sum_candidate[1]
    m_s_cand_lon = min_sum_candidate[2]

    m_m_cand_name = minimax_candidate[0]
    m_m_cand_lat = minimax_candidate[1]
    m_m_cand_lon = minimax_candidate[2]

    # turning the students dict into a list of (name, lon, lat) tuples for the kml helpers
    student_points = [
        (student, students[student]["lon"], students[student]["lat"])
        for student in students
    ]

    # first half: all student points, second half: the two optimal candidates
    student_placemarks = build_points_placemarks(student_points, "studentStyle")
    min_sum_placemark = build_point_placemark(
        m_s_cand_name, m_s_cand_lon, m_s_cand_lat, "msStyle"
    )
    minimax_placemark = build_point_placemark(
        m_m_cand_name, m_m_cand_lon, m_m_cand_lat, "mmStyle"
    )

    if student_placemarks:
        point_placemarks = (
            f"{student_placemarks}\n{min_sum_placemark}\n{minimax_placemark}"
        )
    else:
        point_placemarks = f"{min_sum_placemark}\n{minimax_placemark}"

    # lines from each student to the minimax meeting point
    route_placemark = build_routes_placemarks(
        student_points, m_m_cand_lon, m_m_cand_lat
    )

    if route_placemark:
        content = f"{point_placemarks}\n{route_placemark}"
    else:
        content = point_placemarks

    styles_list = [
        ("studentStyle", "ffff0000"),
        ("msStyle", "ff0000ff"),
        ("mmStyle", "ff00ff00"),
    ]
    styles = build_styles_block(styles_list)

    kml_full = build_kml_document(styles, content)

    with open(f"{filename}.kml", mode="w", encoding="utf-8") as kml_file:
        kml_file.write(kml_full)


def build_kml_document(styles_block, content_block):
    """Helper function that takes a kml styles and kml content, then formats a full
    kml document with header and body, ready for export"""

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
  <Document>
{styles_block}
{content_block}
  </Document>
</kml>"""


def run_planner(filepath):
    """runs the whole program, prints the minimal total distance and the optimization"""

    csv_data = load_data(filepath)
    students = csv_data[0]
    candidates = csv_data[1]
    best_candidates = filter_by_time(candidates, students)
    if not best_candidates:
        print("Error: no meeting point fits the timeslots")
        return
    min_sum_cand = find_min_sum(best_candidates, students)
    minimax_cand = find_optimal_recursive(best_candidates, students)
    export_kml("myKml", students, min_sum_cand, minimax_cand)

    min_sum_value = sum(
        distance(
            min_sum_cand[1],
            min_sum_cand[2],
            students[student]["lat"],
            students[student]["lon"],
        )
        for student in students
    )
    minimax_value = max(
        distance(
            minimax_cand[1],
            minimax_cand[2],
            students[student]["lat"],
            students[student]["lon"],
        )
        for student in students
    )

    print(
        f"Meeting point (Min-Sum): {min_sum_cand[0]} "
        f"Total distance sum: {min_sum_value:.2f} km"
    )
    print(
        f"Meeting point (Minimax): {minimax_cand[0]} "
        f"Maximum distance: {minimax_value:.2f} km"
    )


if __name__ == "__main__":
    # random sample data used across tests
    s_group = {
        "Anna": {"lat": 50.10, "lon": 8.60, "time": ("10:00", "14:00")},
        "Ben": {"lat": 50.10, "lon": 8.80, "time": ("11:00", "13:00")},
    }
    s_clash = {
        "Anna": {"lat": 50.10, "lon": 8.60, "time": ("08:00", "10:00")},
        "Ben": {"lat": 50.10, "lon": 8.80, "time": ("11:00", "13:00")},
    }

    p_mid = ("Mid Cafe", 50.10, 8.70, "09:00", "15:00")
    p_west = ("West Lib", 50.10, 8.61, "10:00", "12:00")
    p_east = ("East Hub", 50.10, 8.79, "10:00", "12:00")
    p_closed = ("Late Bar", 50.10, 8.70, "18:00", "23:00")

    test_points = [("Anna", 8.60, 50.10), ("Ben", 8.80, 50.10)]
    test_styles = [
        ("studentStyle", "ffff0000"),
        ("msStyle", "ff0000ff"),
        ("mmStyle", "ff00ff00"),
    ]

    # 1. Tests for distance
    print("--- distance ---")
    print(distance(50.1072, 8.6638, 50.1072, 8.6638))
    print(distance(0.0, 0.0, 0.0, 1.0))
    print(distance(50.1072, 8.6638, 50.1109, 8.6821))

    # 2. Tests for filter_by_time
    print("\n--- filter_by_time ---")
    print(filter_by_time([p_mid, p_closed], s_group))
    print(filter_by_time([p_mid], s_clash))
    print(filter_by_time([p_closed], s_group))

    # 3. Tests for find_min_sum
    print("\n--- find_min_sum ---")
    print(find_min_sum([p_west, p_mid, p_east], s_group))
    print(find_min_sum([p_west], s_group))
    print(find_min_sum([], s_group))

    # 4. Tests for find_better
    print("\n--- find_better ---")
    print(find_better(p_mid, p_west, s_group))
    print(find_better(p_west, p_mid, s_group))
    print(find_better(p_west, p_east, s_group))

    # 5. Tests for find_optimal_recursive
    print("\n--- find_optimal_recursive ---")
    print(find_optimal_recursive([p_west], s_group))
    print(find_optimal_recursive([p_west, p_mid], s_group))
    print(find_optimal_recursive([p_west, p_east, p_mid], s_group))

    # 6. Tests for build_point_placemark
    print("\n--- build_point_placemark ---")
    print(build_point_placemark("Anna", 8.60, 50.10, "studentStyle"))
    print(build_point_placemark("Mid Cafe", 8.70, 50.10, "msStyle"))
    print(build_point_placemark("West Lib", 8.61, 50.10, "mmStyle"))

    # 7. Tests for build_points_placemarks
    print("\n--- build_points_placemarks ---")
    print(build_points_placemarks(test_points, "studentStyle"))
    print(build_points_placemarks([test_points[0]], "msStyle"))
    print(build_points_placemarks([], "studentStyle"))

    # 8. Tests for build_route_placemark
    print("\n--- build_route_placemark ---")
    print(build_route_placemark(8.60, 50.10, 8.70, 50.10))
    print(build_route_placemark(8.80, 50.10, 8.70, 50.10, "Route Ben"))
    print(build_route_placemark(8.70, 50.10, 8.70, 50.10, "Zero Route"))

    # 9. Tests for build_routes_placemarks
    print("\n--- build_routes_placemarks ---")
    print(build_routes_placemarks(test_points, 8.70, 50.10))
    print(build_routes_placemarks([test_points[0]], 8.70, 50.10))
    print(build_routes_placemarks([], 8.70, 50.10))

    # 10. Tests for build_style
    print("\n--- build_style ---")
    print(build_style("studentStyle", "ffff0000"))
    print(build_style("msStyle", "ff0000ff"))
    print(build_style("mmStyle", "ff00ff00"))

    # 11. Tests for build_styles_block
    print("\n--- build_styles_block ---")
    print(build_styles_block(test_styles))
    print(build_styles_block([test_styles[0]]))
    print(build_styles_block([]))

    # 12. Tests for build_kml_document
    print("\n--- build_kml_document ---")
    print(build_kml_document("<Style id='s'/>", "<Placemark/>"))
    print(build_kml_document("", "<Placemark/>"))
    print(build_kml_document("", ""))

    # 13. Tests for export_kml
    print("\n--- export_kml ---")
    export_kml("test_kml_1", s_group, p_west, p_mid)
    print("Exported test_kml_1.kml")
    export_kml("test_kml_2", {"Anna": s_group["Anna"]}, p_mid, p_mid)
    print("Exported test_kml_2.kml")
    export_kml("test_kml_3", {}, p_west, p_mid)
    print("Exported test_kml_3.kml")

    # 14. Actual program
    print("\n--- runner ---")
    run_planner("meetup.csv")