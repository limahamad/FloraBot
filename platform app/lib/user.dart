import 'package:florabot/home.dart';
import 'package:florabot/welcome_page.dart';
import 'package:flutter/material.dart';
import 'package:firebase_auth/firebase_auth.dart';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'weather.dart';

class UserScreen extends StatefulWidget {
  @override
  _UserScreenState createState() => _UserScreenState();
}

Widget _buildInfoBox(IconData icon, String title, VoidCallback onTap) {
  return Card(
    margin: EdgeInsets.symmetric(vertical: 8),
    shape: RoundedRectangleBorder(
      borderRadius: BorderRadius.circular(16),
    ),
    elevation: 2,
    child: ListTile(
      leading: Icon(icon, color: Colors.green, size: 28),
      title: Text(
        title,
        style: TextStyle(fontSize: 18, fontWeight: FontWeight.w500),
      ),
      trailing: Icon(Icons.arrow_forward_ios, size: 18, color: Colors.grey),
      onTap: onTap,
    ),
  );
}

class _UserScreenState extends State<UserScreen> {
  final FirebaseAuth _auth = FirebaseAuth.instance;
  String? profilePicUrl;

  void _showInputDialog(BuildContext context, String title, String hint, Function(String) onSubmitted) {
    final TextEditingController controller = TextEditingController();
    showDialog(
      context: context,
      builder: (context) {
        return AlertDialog(
          title: Text(title),
          content: TextField(
            controller: controller,
            decoration: InputDecoration(hintText: hint),
            obscureText: title.toLowerCase().contains('password'),
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.of(context).pop(),
              child: Text('Cancel'),
            ),
            ElevatedButton(
              onPressed: () {
                onSubmitted(controller.text);
                Navigator.of(context).pop();
              },
              child: Text('OK'),
            ),
          ],
        );
      },
    );
  }

  @override
  void initState() {
    super.initState();
    getUserPic().then((url) {
      setState(() {
        profilePicUrl = url;
      });
    });
  }

  Future<String?> getUserPic() async {
    var userId = _auth.currentUser?.uid;
    if (userId == null) return null;

    var doc = await FirebaseFirestore.instance.collection('users').doc(userId).get();
    if (doc.exists) {
      var data = doc.data();
      return data?['pic'];
    }
    return null;
  }

  @override
  Widget build(BuildContext context) {
    final User? user = _auth.currentUser;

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
                CircleAvatar(
                  radius: 50,
                  backgroundImage: NetworkImage(
                    profilePicUrl != null && profilePicUrl!.isNotEmpty
                        ? profilePicUrl!
                        : 'https://thumbs.dreamstime.com/b/illustration-female-farmer-avatar-wearing-hat-overalls-representing-agriculture-farming-sustainability-isolated-white-349790690.jpg',
                  ),
                ),
                SizedBox(height: 12),
                Text(
                  user?.displayName ?? "Username",
                  style: TextStyle(
                    fontSize: 24,
                    fontWeight: FontWeight.bold,
                    color: Colors.white,
                  ),
                ),
                SizedBox(height: 6),
                Text(
                  user?.email ?? "user@example.com",
                  style: TextStyle(
                    fontSize: 16,
                    color: Colors.white,
                  ),
                ),
              ],
            ),
          ),
          SizedBox(height: 20),
          Expanded(
            child: ListView(
              padding: EdgeInsets.symmetric(horizontal: 20, vertical: 10),
              children: [
                _buildInfoBox(Icons.person, "Change Name", () {
                  _showInputDialog(context, "Change Name", "Enter new name", (value) {
                    user?.updateDisplayName(value);
                  });
                }),
                _buildInfoBox(Icons.email, "Change Email", () {
                  _showInputDialog(context, "Change Email", "Enter new email", (value) {
                    user?.updateEmail(value);
                  });
                }),
                _buildInfoBox(Icons.lock, "Change Password", () {
                  _showInputDialog(context, "Change Password", "Enter new password", (value) {
                    user?.updatePassword(value);
                  });
                }),
                _buildInfoBox(Icons.logout, "Log Out", () async {
                  await _auth.signOut();
                  Navigator.pushReplacement(context, MaterialPageRoute(builder: (context) =>WelcomePage()));
                }),
              ],
            ),
          ),
        ],
      ),
      bottomNavigationBar: bottomNavBar(context),
    );
  }

  Widget bottomNavBar(BuildContext context) {
    final user = FirebaseAuth.instance.currentUser;

    if (user == null) {
      return Container(
        height: 80,
        decoration: BoxDecoration(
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
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                color: Colors.white,
              ),
              padding: EdgeInsets.all(10),
              child: GestureDetector(
                onTap: () {
                  Navigator.push(
                    context,
                    MaterialPageRoute(builder: (context) => HomeScreen()),
                  );
                },
                child: Icon(Icons.home, color: Colors.green, size: 30),
              ),
            ),
            Transform.translate(
              offset: Offset(0, -20),
              child: Container(
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  color: Colors.white,
                  boxShadow: [
                    BoxShadow(
                      color: Colors.black.withOpacity(0.2),
                      spreadRadius: 2,
                      blurRadius: 5,
                      offset: Offset(0, 3),
                    ),
                  ],
                ),
                padding: EdgeInsets.all(15),
                child: CircleAvatar(
                  radius: 25,
                  backgroundImage: AssetImage('assets/default_avatar.png'),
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
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  color: Colors.white,
                ),
                padding: EdgeInsets.all(10),
                child: Icon(Icons.cloud_rounded, color: Colors.green, size: 30),
              ),
            ),
          ],
        ),
      );
    }

    return StreamBuilder<DocumentSnapshot>(
      stream: FirebaseFirestore.instance.collection('users').doc(user.uid).snapshots(),
      builder: (context, snapshot) {
        String? imageUrl;
        if (snapshot.hasData && snapshot.data != null) {
          final data = snapshot.data!.data() as Map<String, dynamic>?;
          imageUrl = data?['pic'];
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
}