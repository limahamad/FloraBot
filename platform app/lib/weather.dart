import 'package:flutter/material.dart';
import 'package:florabot/home.dart';
import 'package:florabot/user.dart';

class WeatherScreen extends StatelessWidget {
  final List<Map<String, dynamic>> forecast = [
    {
      'date': ' Thu',
      'temp': 19.0,
      'weather':'Partly Cloudy',
      'icon': '02d',
    },
    {
      'date': 'Fri',
      'temp': 20.0,
     'weather':'Partly Cloudy',
      'icon': '02d',
    },
    {
      'date': 'Sat',
      'temp': 21.5,
      'weather': 'Partly Cloudy',
      'icon': '02d',
    },
    {
      'date': 'Sun',
      'temp': 15.0,
     'weather':'Partly Cloudy',
      'icon': '02d',
    },
    {
      'date': 'Mon',
      'temp': 16.0,
      'weather':'Partly Cloudy',
      'icon': '02d',
    },
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Color(0xFFF6F6F6),
      body: Column(
        children: [
          Container(
            width: 375,
            padding: EdgeInsets.symmetric(vertical: 60),
            decoration: BoxDecoration(
              color: Color.fromRGBO(132, 190, 7, 1),
              borderRadius: BorderRadius.only(
                bottomLeft: Radius.circular(80),
                bottomRight: Radius.circular(80),
              ),
              boxShadow: [
                BoxShadow(
                  color: Colors.grey.withOpacity(0.5),
                  spreadRadius: 1,
                  blurRadius: 8,
                  offset: Offset(0, 3),
                ),
              ],
            ),
            child: Column(
              children: [
                Text(
                  'Irbid - Jordan',
                  style: TextStyle(
                    fontFamily: 'Oswald',
                    fontSize: 24,
                    fontWeight: FontWeight.bold,
                    color: Colors.white,
                  ),
                ),
                SizedBox(height: 10),
                Text(
                  "${forecast[0]['temp'].toStringAsFixed(1)}°C",
                  style: TextStyle(
                    fontFamily: 'Oswald',
                    fontSize: 75,
                    fontWeight: FontWeight.bold,
                    color: Colors.white,
                  ),
                ),
              ],
            ),
          ),
          Expanded(
            child: ListView.builder(
              itemCount: forecast.length,
              itemBuilder: (context, index) {
                var day = forecast[index];
                return Card(
                  margin: EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(20),
                  ),
                  child: ListTile(
                    leading: Image.network("https://openweathermap.org/img/wn/${day['icon']}@2x.png"),
                    title: Text(
                      day['date'],
                      style: TextStyle(fontWeight: FontWeight.bold),
                    ),
                    subtitle: Text(day['weather']),
                    trailing: Text(
                      "${day['temp'].toStringAsFixed(1)}°C",
                      style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
                    ),
                  ),
                );
              },
            ),
          ),
        ],
      ),
      bottomNavigationBar: _bottomNavBar(context),
    );
  }

  Widget _bottomNavBar(BuildContext context) {
    return Container(
          height: 80,
          decoration: const BoxDecoration(
            color: Color.fromARGB(255, 132, 190, 7),
            borderRadius: BorderRadius.only(
              topLeft: Radius.circular(20),
              topRight: Radius.circular(20),
            ),
          ),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.spaceAround,
            children: [
              Container(
                decoration: const BoxDecoration(
                  shape: BoxShape.circle,
                  color: Colors.white,
                ),
                padding: const EdgeInsets.all(10),
                child: GestureDetector(
                  onTap: () {
                    Navigator.push(
                      context,
                      MaterialPageRoute(builder: (context) => HomeScreen()),
                    );
                  },
                  child: const Icon(Icons.home, color: Color.fromRGBO(169, 189, 79, 1), size: 30),
                ),
              ),
              Transform.translate(
                offset: const Offset(0, -20),
                child: GestureDetector(
                  onTap: () {
                    Navigator.push(
                      context,
                      MaterialPageRoute(builder: (context) => UserScreen()),
                    );
                  },
                  child: Container(
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: Colors.white,
                      boxShadow: [
                        BoxShadow(
                          color: Colors.black.withOpacity(0.2),
                          spreadRadius: 2,
                          blurRadius: 5,
                          offset: const Offset(0, 3),
                        ),
                      ],
                    ),
                    padding: const EdgeInsets.all(15),
                    child: CircleAvatar(
                      radius: 25,
                      backgroundImage: NetworkImage(
                        'https://thumbs.dreamstime.com/b/happy-smiling-young-european-boy-hat-character-avatar-vector-illustration-304300521.jpg',
                      ),
                    ),
                  ),
                ),
              ),
              GestureDetector(
                onTap: () {
                  Navigator.push(
                    context,
                    MaterialPageRoute(builder: (context) => WeatherScreen()),
                  );
                },
                child: Container(
                  decoration: const BoxDecoration(
                    shape: BoxShape.circle,
                    color: Colors.white,
                  ),
                  padding: const EdgeInsets.all(10),
                  child: Icon(Icons.cloud_rounded, color: Color.fromRGBO(169, 189, 79, 1), size: 30),
                ),
              ),
            ],
          ),
        );
  }
}
