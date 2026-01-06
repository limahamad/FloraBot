import 'package:florabot/home.dart';
import 'package:florabot/plant_model.dart';
import 'package:florabot/user.dart';
import 'package:florabot/weather.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:firebase_auth/firebase_auth.dart';
import 'package:cloud_firestore/cloud_firestore.dart';

class PlantScreen extends StatelessWidget {
  final Plant plantData;
  PlantScreen({super.key, required this.plantData});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.white,
      body: ChangeNotifierProvider(
        create: (_) => PlantProvider(),
        child: Builder(
          builder: (context) {
            final provider = Provider.of<PlantProvider>(context);

            return Stack(
              children: [
                SingleChildScrollView(
                  child: Column(
                    children: [
                      
                      Container(
                        width: double.infinity,
                        padding: EdgeInsets.symmetric(vertical: 20),
                        color: Color.fromARGB(255, 132, 190, 7),
                        child: Center(
                          child: Text(
                            'Plant ${plantData.plantId}',
                            style: TextStyle(
                              fontSize: 24,
                              fontWeight: FontWeight.bold,
                              color: Colors.white,
                              fontFamily: 'Oswald',
                            ), 
                          ),
                        ),
                      ),

                      SizedBox(height: 16),

                     
                      Container(
                        width: MediaQuery.of(context).size.width * 0.85,
                        alignment: Alignment.centerLeft,
                        child: Text(
                          "Image",
                          style: TextStyle(
                            fontSize: 45,
                            fontWeight: FontWeight.bold,
                            fontFamily: 'Oswald',
                            color: Color.fromRGBO(132, 190, 7, 1),
                          ),
                        ),
                      ),

                      SizedBox(height: 12),

                      
                      Row(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          imageTypeButton("RGB", provider, "imageUrl"),
                          SizedBox(width: 12),
                          imageTypeButton("NDVI", provider, "ndviUrl"),
                          SizedBox(width: 12),
                          imageTypeButton("Disease", provider, "diseaseUrl"),
                        ],
                      ),

                      SizedBox(height: 12),

                      
                      Container(
                        width: MediaQuery.of(context).size.width * 0.85,
                        padding: EdgeInsets.all(16),
                        decoration: BoxDecoration(
                          color: Color.fromARGB(255, 132, 190, 7),
                          borderRadius: BorderRadius.circular(10),
                        ),
                        child: ClipRRect(
                          borderRadius: BorderRadius.circular(10),
                          child: Image.network(
                            provider.getCurrentImage(plantData),
                            height: 200,
                            width: double.infinity,
                            fit: BoxFit.cover,
                          ),
                        ),
                      ),

                      SizedBox(height: 16),

                      
                      sectionTitle("Description", context),
                      sectionBox(plantData.description ?? "", context),

                      SizedBox(height: 16),

                      
                      sectionTitle("Suggession", context),
                      sectionBox(plantData.ssg ?? "", context),

                      SizedBox(height: 16),

                    
                      sectionTitle("Expected Diseases", context),
                      Container(
                        width: MediaQuery.of(context).size.width * 0.85,
                        padding: EdgeInsets.all(16),
                        decoration: BoxDecoration(
                          color: Color.fromARGB(255, 132, 190, 7),
                          borderRadius: BorderRadius.circular(10),
                        ),
                        child: Table(
                          border: TableBorder.all(
                            color: Colors.white,
                            borderRadius: BorderRadius.circular(10),
                          ),
                          children: [
                            TableRow(
                              children: [
                                tableCell("Disease Name", isHeader: true),
                                tableCell("Accuracy Rate", isHeader: true),
                              ],
                            ),
                            TableRow(
                              children: [
                                tableCell("Powdery Mildew"),
                                tableCell("73.5%"),
                              ],
                            ),
                             TableRow(
                              children: [
                                tableCell("Bacterial Leaf Blight"),
                                tableCell("14.35%"),
                              ],
                            ),
                          ],
                        ),
                      ),

                      SizedBox(height: 100),
                    ],
                  ),
                ),

                Align(
                  alignment: Alignment.bottomCenter,
                  child: bottomNavBar(context),
                ),
              ],
            );
          },
        ),
      ),
    );
  }


  Widget imageTypeButton(String title, PlantProvider provider, String type) {
    bool isSelected = provider.selectedImageType == type;

    return GestureDetector(
      onTap: () => provider.changeImageType(type),
      child: Container(
        padding: EdgeInsets.symmetric(vertical: 10, horizontal: 20),
        decoration: BoxDecoration(
          color: Colors.transparent,
          border: Border.all(
            color: isSelected ? Color.fromRGBO(95, 138, 2, 1) : Color.fromRGBO(169, 189, 79, 1),
            width: 2,
          ),
          borderRadius: BorderRadius.circular(10),
        ),
        child: Text(
          title,
          style: TextStyle(
            color: isSelected ? Color.fromRGBO(95, 138, 2, 1) : Color.fromRGBO(169, 189, 79, 1),
            fontWeight: FontWeight.bold,
            fontSize: 16,
          ),
        ),
      ),
    );
  }

  Widget sectionTitle(String title, BuildContext context) {
    return Container(
      width: MediaQuery.of(context).size.width * 0.85,
      alignment: Alignment.centerLeft,
      child: Text(
        title,
        style: TextStyle(
          fontSize: 45,
          fontWeight: FontWeight.bold,
          fontFamily: 'Oswald',
          color: Color.fromRGBO(132, 190, 7, 1),
        ),
      ),
    );
  }

  Widget sectionBox(String content, BuildContext context) {
    
    return Container(
      width: MediaQuery.of(context).size.width * 0.85,
      padding: EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Color.fromARGB(255, 132, 190, 7),
        borderRadius: BorderRadius.circular(10),
      ),
      child: Text(
        content,
        style: TextStyle(
          fontSize: 16,
          color: Colors.white,
          fontFamily: 'Oswald',
        ),
      ),
    );
  }

  Widget tableCell(String content, {bool isHeader = false}) {
    return Padding(
      padding: const EdgeInsets.all(8.0),
      child: Text(
        content,
        style: TextStyle(
          color: Colors.white,
          fontWeight: isHeader ? FontWeight.bold : FontWeight.normal,
        ),
      ),
    );
  }
}

class PlantProvider extends ChangeNotifier {
  String selectedImageType = "imageUrl";

  void changeImageType(String type) {
    selectedImageType = type;
    notifyListeners();
  }

  String getCurrentImage(Plant plant) {
    switch (selectedImageType) {
      case "ndviUrl":
        return plant.ndviUrl ?? "";
      case "diseaseUrl":
        return plant.diseaseUrl ?? "";
      default:
        return plant.imageUrl ?? "";
    }
  }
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
    }
  );
}