import psycopg2

def connect_to_db():

    con = psycopg2.connect("dbname=horse user=muhammad password='huntern1'")
    cur = con.cursor()
    cur.execute("DROP TABLE IF EXISTS DISTANCES")

    sql = '''CREATE TABLE DISTANCES(
      id INTEGER PRIMARY KEY,
      event_date VARCHAR(50),
      event_location VARCHAR(50),
      event_class VARCHAR(20),
      event_distance REAL,
      runner_1 VARCHAR(50),
      runner_2 VARCHAR(50),
      distance_beaten REAL,
      event_going VARCHAR(30),
      runner_comment VARCHAR(1000)
      );
      INSERT INTO DISTANCES VALUES
      (1, '2020-03-07', 'Meydan', 'G1', 9, 'barney-roy', 'magic-lily', '1.75', 'Gd', 'ssgrgreh'),
      (2,'2020-03-07', 'Meydan', 'G1', 9, 'barney-roy', 'spotify', '3.25', 'Gd', 'settled rear, smooth progress 2f out, led 1f out, ran on wel'),
      (3, '2020-03-07', 'Meydan', 'G1', 9, 'barney-roy', 'dream-castle', '5.75', 'Gd', 'settled rear, smooth progress 2f out, led 1f out, ran on'),
      (4, '2020-03-07', 'Meydan', 'G1', 9, 'barney-roy', 'masaarr', '15.5', 'Gd', 'settled rear, smooth progress 2f out, le'),
      (5, '2020-01-30', 'Meydan', 'G2', 9, 'barney-roy', 'mountain-hunter', '8.5', 'Gd', 'mid-division'),
      (6, '2019-06-18', 'Ascot', '1G1', 8, 'magic-lily', 'spotify', '-4.0', 'Gd', 'sweating; edgy; midfield, driven ov'),
      (7, '2019-06-18', 'Ascot', '1G1', 8, 'magic-lily', 'one-master', '10.0', 'Gd', 'sweating; edgy; midfield, driven ov'),
      (8, '2019-06-18', 'Ascot', '1G1', 8, 'spotify', 'barney-roy', '6.0', 'Gd', 'sweating; edgy; midfield, driven ov'),
      (9, '2019-06-18', 'Ascot', '1G1', 8, 'spotify', 'one-master', '-4.0', 'Gd', 'sweating; edgy; midfield, driven ov'),
      (10, '2019-06-18', 'Ascot', '1G1', 8, 'barney-roy', 'one-master', '2.0', 'Gd', 'k; edgy; midfield, driven ov'),
      (11, '2020-01-30', 'Meydan', 'G2', 9, 'masaarr', 'mountain-hunter', '0.0', 'Gd', 'lol'),
      (12, '2020-01-30', 'Meydan', 'G2', 9, 'spotify', 'magic-lily', '0.0', 'Gd', 'lol'),
      (13, '2020-01-30', 'Meydan', 'G2', 9, 'spotify', 'magic-lily', '-4.0', 'GdF', 'hahah'),
      (14, '2020-01-30', 'Meydan', 'G3', 10, 'spotify', 'magic-lily', '-10.0', 'sft', 'LMFAO'),
      (15, '2019-03-18', 'Ascot', 'Hc', 10, 'spotify', 'barney-roy', '-11.0', 'Hy', 'lel; lol; lmfao, driven ov'),
      (16, '2019-04-07', 'Ascot', 'G2', 7, 'magic-lily', 'barney-roy', '3.75', 'Gd', 'RPFP'),
      (17, '2018-12-23', 'Hamilton', 'Hc', 8, 'magic-lily', 'barney-roy', '-9.00', 'Sft', 'driven'),
      (18, '2017-11-18', 'York', 'G3', 8, 'barney-roy', 'one-master', '-2.0', 'Gd', 'dodgy; lost on purpose')

      '''

    cur.execute(sql)
    print("The number of events: ", cur.rowcount)

    # Find distances between two rivals in question

    between_runners_sql = '''
	 SELECT D1.event_date, D1.event_location, D1.event_class, D1.event_distance, D1.runner_1, D1.runner_2,
	 D1.distance_beaten, D1.event_going, D1.runner_comment
	 FROM DISTANCES D1 WHERE (D1.runner_1 = 'barney-roy' AND D1.runner_2 = 'magic-lily') OR
	 (D1.runner_1 = 'magic-lily' AND D1.runner_2 = 'barney-roy');

	 '''
    # Find distances between common runners but not between each other
    # Common runners appearing in index 6

    common_runners_sql = '''
	 SELECT D1.id, D1.event_date, D1.event_location, D1.event_class, D1.event_distance, D1.runner_1, D1.runner_2,
	 D1.distance_beaten, D1.event_going, D1.runner_comment, D2.id, D2.event_date, D2.event_location, D2.event_class,
	 D2.event_distance, D2.runner_1, D2.runner_2, D2.distance_beaten, D2.event_going, D2.runner_comment
	 FROM DISTANCES D1
	 INNER JOIN DISTANCES D2 ON D1.runner_2 = D2.runner_2 AND
	 D1.runner_1 = 'barney-roy' AND D2.runner_1 = 'magic-lily' AND
	 D1.event_date != D2.event_date

	 '''

    common_runners_sql = '''
	 SELECT D1.id, D1.event_date, D1.event_location, D1.event_class, D1.event_distance, D1.runner_1, D1.runner_2,
	 D1.distance_beaten, D1.event_going, D1.runner_comment, D2.id, D2.event_date, D2.event_location, D2.event_class,
	 D2.event_distance, D2.runner_1, D2.runner_2, D2.distance_beaten, D2.event_going, D2.runner_comment
	 FROM DISTANCES D1
	 INNER JOIN DISTANCES D2 ON D1.runner_2 = D2.runner_2 AND
	 D1.runner_1 = 'barney-roy' AND D2.runner_1 = 'magic-lily'
	 AND D1.event_date != D2.event_date;

	 '''


    # Same as above but common runners appear in index 5

    common_runners_sql_2 = '''
	  SELECT D1.id, D1.event_date, D1.event_location, D1.event_class, D1.event_distance, D1.runner_1, D1.runner_2,
	  D1.distance_beaten, D1.event_going, D1.runner_comment, D2.id, D2.event_date, D2.event_location, D2.event_class,
	  D2.event_distance, D2.runner_1, D2.runner_2, D2.distance_beaten, D2.event_going, D2.runner_comment
	  FROM DISTANCES D1
	  INNER JOIN DISTANCES D2 ON D1.runner_1 = D2.runner_1 AND
	  D1.runner_2 = 'barney-roy' AND D2.runner_2 = 'magic-lily';

	  '''

    cur.execute(between_runners_sql)
    row = cur.fetchmany()
    while row:
      for i in row:
	  print(i)
      row = cur.fetchmany()

    cur.execute(common_runners_sql)
    row = cur.fetchmany()
    while row:
      for i in row:
	  print(i)
      row = cur.fetchmany()

    cur.execute(common_runners_sql_2)
    row = cur.fetchmany()
    while row:
      for i in row:
	  print(i)
      row = cur.fetchmany()

    cur.close()
    con.close()


