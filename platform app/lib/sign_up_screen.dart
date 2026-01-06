import 'package:florabot/login.dart';
import 'package:flutter/material.dart';
import 'package:firebase_auth/firebase_auth.dart';
import 'package:cloud_firestore/cloud_firestore.dart';

class SignUpScreen extends StatefulWidget {
  @override
  State<SignUpScreen> createState() => _SignUpScreenState();
}

class _SignUpScreenState extends State<SignUpScreen> {
  TextEditingController email = TextEditingController();
  TextEditingController password = TextEditingController();
  TextEditingController conPass = TextEditingController();
  TextEditingController farmCount = TextEditingController();
  String? selectedPlant;
  final _formKey = GlobalKey<FormState>();
  bool loading = false;

  Widget buildTextField({
    required TextEditingController controller,
    required String hintText,
    bool obscureText = false,
    TextInputType keyboardType = TextInputType.text,
    required Color hintColor,
    required String? Function(String?) validator,
  }) {
    return TextFormField(
      controller: controller,
      obscureText: obscureText,
      keyboardType: keyboardType,
      decoration: InputDecoration(
        hintText: hintText,
        hintStyle: TextStyle(color: hintColor),
        filled: true,
        fillColor: Color.fromRGBO(132, 190, 7, 0.2),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(20),
          borderSide: BorderSide.none,
        ),
      ),
      validator: validator,
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      resizeToAvoidBottomInset: true,
      body: SafeArea(
        child: SingleChildScrollView(
          padding: EdgeInsets.symmetric(horizontal: 16),
          child: Form(
            key: _formKey,
            child: Column(
              children: [
                // Header
                Container(
                  width: double.infinity,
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
                        blurRadius: 5,
                        offset: Offset(0, 3),
                      ),
                    ],
                  ),
                  child: Center(
                    child: Text(
                      "SIGN UP",
                      style: TextStyle(
                        fontFamily: 'Oswald',
                        fontSize: 75,
                        fontWeight: FontWeight.bold,
                        color: Colors.white,
                      ),
                    ),
                  ),
                ),

                SizedBox(height: 30),

                // Form fields
                buildTextField(
                  controller: email,
                  hintText: 'Email',
                  hintColor: Color.fromRGBO(132, 190, 7, 1),
                  validator: (value) {
                    if (!value!.contains('@')) {
                      return 'Email not valid';
                    }
                    return null;
                  },
                ),
                SizedBox(height: 20),
                buildTextField(
                  controller: password,
                  hintText: 'Password',
                  obscureText: true,
                  hintColor: Color.fromRGBO(132, 190, 7, 1),
                  validator: (value) {
                    if (value!.length < 6) {
                      return 'Password at least 6 characters';
                    }
                    return null;
                  },
                ),
                SizedBox(height: 20),
                buildTextField(
                  controller: conPass,
                  hintText: 'Confirm password',
                  obscureText: true,
                  hintColor: Color.fromRGBO(132, 190, 7, 1),
                  validator: (value) {
                    if (value != password.text) {
                      return 'Password does not match';
                    }
                    return null;
                  },
                ),
                SizedBox(height: 20),
                buildTextField(
                  controller: farmCount,
                  hintText: 'How many farms you have?',
                  keyboardType: TextInputType.number,
                  hintColor: Color.fromRGBO(132, 190, 7, 1),
                  validator: (value) {
                    if (value!.isEmpty) {
                      return 'Please enter farm count';
                    }
                    return null;
                  },
                ),
                SizedBox(height: 20),

                // Dropdown
                DropdownButtonFormField<String>(
                  decoration: InputDecoration(
                    filled: true,
                    fillColor: Color.fromRGBO(132, 190, 7, 0.2),
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(20),
                      borderSide: BorderSide.none,
                    ),
                  ),
                  hint: Text('Choose Plant', style: TextStyle(color: Color.fromRGBO(132, 190, 7, 1))),
                  value: selectedPlant,
                  onChanged: (newValue) {
                    setState(() {
                      selectedPlant = newValue;
                    });
                  },
                  items: ['Corn', 'Tomato'].map((plant) {
                    return DropdownMenuItem(
                      value: plant,
                      child: Text(plant),
                    );
                  }).toList(),
                ),

                SizedBox(height: 30),

                // Sign up button
                loading
                    ? CircularProgressIndicator()
                    : GestureDetector(
                        onTap: () async {
                          if (_formKey.currentState!.validate()) {
                            setState(() {
                              loading = true;
                            });
                            try {
                              final userAuth = await FirebaseAuth.instance
                                  .createUserWithEmailAndPassword(
                                      email: email.text,
                                      password: password.text);

                              await FirebaseFirestore.instance
                                  .collection('users')
                                  .doc(userAuth.user!.uid)
                                  .set({
                                'email': email.text,
                                'password': password.text,
                                'farmCount': farmCount.text,
                                'selectedPlant': selectedPlant,
                              });

                              Navigator.pushReplacement(
                                  context,
                                  MaterialPageRoute(
                                      builder: (context) => Login()));
                            } catch (e) {
                              print(e);
                            }
                            setState(() {
                              loading = false;
                            });
                          }
                        },
                        child: Container(
                          width: 260,
                          height: 50,
                          decoration: BoxDecoration(
                            color: Color.fromRGBO(132, 190, 7, 1),
                            borderRadius: BorderRadius.circular(20),
                            boxShadow: [
                              BoxShadow(
                                color: Colors.grey.withOpacity(0.5),
                                spreadRadius: 1,
                                blurRadius: 5,
                                offset: Offset(0, 3),
                              ),
                            ],
                          ),
                          child: Center(
                            child: Text(
                              "Sign Up",
                              style: TextStyle(
                                fontFamily: 'Oswald',
                                fontSize: 24,
                                fontWeight: FontWeight.bold,
                                color: Colors.white,
                              ),
                            ),
                          ),
                        ),
                      ),

                SizedBox(height: 20),

                Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Text(
                      "Already have an account?",
                      style: TextStyle(
                        fontSize: 16,
                        color: Colors.black54,
                      ),
                    ),
                    TextButton(
                      onPressed: () {
                        Navigator.pushReplacement(
                            context,
                            MaterialPageRoute(
                                builder: (context) => Login()));
                      },
                      child: Text(
                        'Login Now',
                        style: TextStyle(
                          color: Color.fromRGBO(132, 190, 7, 1),
                        ),
                      ),
                    ),
                  ],
                ),

                SizedBox(height: 20),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
