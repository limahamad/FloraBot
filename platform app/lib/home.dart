

import 'package:florabot/plant_model.dart';
import 'package:flutter/material.dart';
import 'package:firebase_auth/firebase_auth.dart';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:marquee/marquee.dart';
import 'package:smooth_page_indicator/smooth_page_indicator.dart';
import 'plant.dart';
import 'user.dart';
import 'weather.dart';

class HomeScreen extends StatefulWidget {
  @override
  _HomeScreenState createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  final FirebaseAuth _auth = FirebaseAuth.instance;
  final PageController _photosController = PageController();

  
  List<bool> checked = [false, false, false, false];

  @override
  Widget build(BuildContext context) {
    final user = _auth.currentUser;

    return Scaffold(
      backgroundColor: const Color(0xFFF6F6F6),
      body: SingleChildScrollView(
        child: Column(
          children: [
            
            Container(
              width: double.infinity,
              height: 60,
              color: const Color.fromRGBO(132, 190, 7, 1),
              child: Center(
                child: SizedBox(
                  height: 30,
                  child: Marquee(
                    text: "Hi ${user?.displayName ?? "Farmer"} - Welcome back to your farm today!",
                    style: const TextStyle(
                      fontSize: 20,
                      fontWeight: FontWeight.bold,
                      fontFamily: 'Oswald',
                      color: Colors.white,
                    ),
                    blankSpace: 50,
                    velocity: 40,
                    pauseAfterRound: const Duration(seconds: 2),
                    startPadding: 20,
                  ),
                ),
              ),
            ),

           
            const Padding(
              padding: EdgeInsets.only(top: 10, left: 17),
              child: Align(
                alignment: Alignment.centerLeft,
                child: Text(
                  "FARM PHOTO",
                  style: TextStyle(
                    fontSize: 45,
                    fontWeight: FontWeight.bold,
                    fontFamily: 'Oswald',
                    color: Color.fromRGBO(132, 190, 7, 1),
                  ),
                ),
              ),
            ),


            Padding(
              padding: const EdgeInsets.all(16.0),
              child: Column(
                children: [
                  ClipRRect(
                    borderRadius: BorderRadius.circular(10),
                    child: Container(
                      height: 180,
                      color: const Color.fromRGBO(132, 190, 7, 1),
                      child: StreamBuilder<DocumentSnapshot>(
                        stream: FirebaseFirestore.instance.collection('users').doc(user?.uid).snapshots(),
                        builder: (context, snapshot) {
                          if (!snapshot.hasData) return const Center(child: CircularProgressIndicator());
                          final data = snapshot.data!.data() as Map<String, dynamic>;
                          final photo = List<String>.from(data['farmpho'] ?? []);
                          if (photo.isEmpty) {
                            return const Center(child: Text("No images found", style: TextStyle(color: Colors.white)));
                          }
                          return PageView.builder(
                            controller: _photosController,
                            itemCount: photo.length,
                            itemBuilder: (context, index) {
                              return Image.network(photo[index], fit: BoxFit.cover);
                            },
                          );
                        },
                      ),
                    ),
                  ),

                  const SizedBox(height: 8),
                  StreamBuilder<DocumentSnapshot>(
                    stream: FirebaseFirestore.instance.collection('users').doc(user?.uid).snapshots(),
                    builder: (context, snapshot) {
                      if (!snapshot.hasData) return const SizedBox.shrink();
                      final data = snapshot.data!.data() as Map<String, dynamic>;
                      final photo = List<String>.from(data['farmpho'] ?? []);
                      return SmoothPageIndicator(
                        controller: _photosController,
                        count: photo.length,
                        effect: WormEffect(
                          dotColor: Colors.green.shade100,
                          activeDotColor: Colors.green,
                          dotHeight: 8,
                          dotWidth: 8,
                        ),
                      );
                    },
                  ),
                ],
              ),
            ),

            const Padding(
              padding: EdgeInsets.only(left: 17, top: 10),
              child: Align(
                alignment: Alignment.centerLeft,
                child: Text(
                  "ALERTS",
                  style: TextStyle(
                    fontSize: 45,
                    fontWeight: FontWeight.bold,
                    fontFamily: 'Oswald',
                    color: Color.fromRGBO(132, 190, 7, 1),
                  ),
                ),
              ),
            ),
            const Padding(
              padding: EdgeInsets.only(left: 17.0, bottom: 8),
              child: Align(
                alignment: Alignment.centerLeft,
                child: Text(
                  "Plants requiring immediate visit and check-up",
                  style: TextStyle(
                    fontSize: 20,
                    fontFamily: 'Oswald',
                    color: Color.fromRGBO(169, 189, 79, 1),
                  ),
                ),
              ),
            ),

            FutureBuilder(
              future: FirebaseFirestore.instance.collection('plants').where('userId', isEqualTo: user?.uid ?? '').get(),
              builder: (context, snapshot) {
                if (!snapshot.hasData) return const Center(child: CircularProgressIndicator());
                if (snapshot.data?.size == 0) {
                  return Text("No plants found", style: TextStyle(fontSize: 16, color: Colors.grey.shade600));
                }
                final data = snapshot.data?.docs.first.data() as Map<String, dynamic>;
                final plants = data['plants'] as List<dynamic>;
                final alertPlants = plants.where((plant) => plant['alert'] == true).toList();

                return Column(
                  children: [
                    alertPlants.isEmpty
                        ? const Text("No alerts for your plants", style: TextStyle(fontSize: 20, color: Colors.red))
                        : Container(
                            height: 110,
                            padding: const EdgeInsets.symmetric(horizontal: 16),
                            child: ListView.builder(
                              scrollDirection: Axis.horizontal,
                              itemCount: alertPlants.length,
                              itemBuilder: (context, index) {
                                final plant = Plant.fromJson(alertPlants[index]);
                                return GestureDetector(
                                  onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => PlantScreen(plantData: plant))),
                                  child: Container(
                                    width: 110,
                                    margin: const EdgeInsets.symmetric(horizontal: 4),
                                    decoration: BoxDecoration(
                                      color: Colors.red,
                                      borderRadius: BorderRadius.circular(10),
                                    ),
                                    child: Column(
                                      mainAxisAlignment: MainAxisAlignment.center,
                                      children: [
                                        const Icon(Icons.local_florist, color: Colors.white, size: 40),
                                        const SizedBox(height: 4),
                                        Center(
                                          child: Text(
                                            'Plant ${plant.plantId}',
                                            style: const TextStyle(
                                              color: Colors.white,
                                              fontFamily: 'Oswald',
                                              fontSize: 16,
                                            ),
                                          ),
                                        ),
                                      ],
                                    ),
                                  ),
                                );
                              },
                            ),
                          ),

                   
                    const Padding(
                      padding: EdgeInsets.only(left: 17, top: 20),
                      child: Align(
                        alignment: Alignment.centerLeft,
                        child: Text(
                          "SUGGESTIONS",
                          style: TextStyle(
                            fontSize: 45,
                            fontWeight: FontWeight.bold,
                            fontFamily: 'Oswald',
                            color: Color.fromRGBO(132, 190, 7, 1),
                          ),
                        ),
                      ),
                    ),
                    const Padding(
                      padding: EdgeInsets.only(left: 17.0, bottom: 8),
                      child: Align(
                        alignment: Alignment.centerLeft,
                        child: Text(
                          "Tips to Improve Tomato Yield",
                          style: TextStyle(
                            fontSize: 20,
                            fontFamily: 'Oswald',
                            color: Color.fromRGBO(169, 189, 79, 1),
                          ),
                        ),
                      ),
                    ),
                    Column(
                      children: List.generate(checked.length, (index) {
                        final suggestions = [
                          "Water consistently to avoid cracking.",
                          "Use compost-rich soil for better nutrition.",
                          "Support tomatoes with stakes or cages.",
                          "Ensure 6–8 hours of daily sunlight."
                        ];
                        return Padding(
                          padding: const EdgeInsets.symmetric(horizontal: 16.0, vertical: 6),
                          child: Container(
                            decoration: BoxDecoration(
                              color: const Color.fromRGBO(132, 190, 7, 1),
                              borderRadius: BorderRadius.circular(10),
                            ),
                            child: CheckboxListTile(
                              value: checked[index],
                              onChanged: (bool? value) {
                                setState(() => checked[index] = value!);
                              },
                              title: Text(
                                suggestions[index],
                                style: const TextStyle(
                                  fontSize: 14,
                                  fontFamily: 'Oswald',
                                  color: Colors.white,
                                ),
                              ),
                              controlAffinity: ListTileControlAffinity.leading,
                              activeColor: Colors.white,
                              checkColor: Colors.green,
                            ),
                          ),
                        );
                      }),
                    ),

                   
                    const Padding(
                      padding: EdgeInsets.only(left: 17, top: 20, bottom: 0),
                      child: Align(
                        alignment: Alignment.centerLeft,
                        child: Text(
                          "FARM",
                          style: TextStyle(
                            fontSize: 45,
                            fontWeight: FontWeight.bold,
                            fontFamily: 'Oswald',
                            color: Color.fromRGBO(132, 190, 7, 1),
                          ),
                        ),
                      ),
                    ),
 const Padding(
                      padding: EdgeInsets.only(left: 17.0, bottom: 8),
                      child: Align(
                        alignment: Alignment.centerLeft,
                        child: Text(
                          "Overview of All Plants in the Farm",
                          style: TextStyle(
                            fontSize: 20,
                            fontFamily: 'Oswald',
                            color: Color.fromRGBO(169, 189, 79, 1),
                          ),
                        ),
                      ),
                    ),
                    GridView.builder(
                      shrinkWrap: true,
                      itemCount: plants.length,
                      padding: const EdgeInsets.symmetric(horizontal: 12.0, vertical: 8),
                      physics: const NeverScrollableScrollPhysics(),
                      gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                        crossAxisCount: 4,
                        crossAxisSpacing: 20,
                        mainAxisSpacing: 20,
                      ),
                      itemBuilder: (context, index) {
                        final plant = Plant.fromJson(plants[index]);
                        final isAlert = plant.alert ?? false;
                        return GestureDetector(
                          onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => PlantScreen(plantData: plant))),
                          child: Container(
                            margin: const EdgeInsets.symmetric(vertical: 4),
                            decoration: BoxDecoration(
                              color: isAlert ? Colors.red : Color.fromARGB(255, 132, 190, 7),
                              borderRadius: BorderRadius.circular(8),
                            ),
                            child: Column(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                const Icon(Icons.local_florist, color: Colors.white, size: 24),
                                const SizedBox(height: 2),
                                Center(
                                  child: Text(
                                    'Plant ${plant.plantId}',
                                    style: const TextStyle(
                                      color: Colors.white,
                                      fontFamily: 'Oswald',
                                      fontSize: 16,
                                    ),
                                  ),
                                ),
                              ],
                            ),
                          ),
                        );
                      },
                    ),
                  ],
                );
              },
            ),
          ],
        ),
      ),
      bottomNavigationBar: bottomNavBar(context),
    );
  }

  Widget bottomNavBar(BuildContext context) {
    final user = FirebaseAuth.instance.currentUser;

    return StreamBuilder<DocumentSnapshot>(
      stream: FirebaseFirestore.instance.collection('users').doc(user?.uid).snapshots(),
      builder: (context, snapshot) {
        String? imageUrl;
        if (snapshot.hasData) {
          final data = snapshot.data!.data() as Map<String, dynamic>;
          imageUrl = data['pic'];
        }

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
                      backgroundImage: imageUrl != null
                          ? NetworkImage(imageUrl)
                          : const AssetImage('assets/default_avatar.png') as ImageProvider,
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
      },
    );
  }
}
    