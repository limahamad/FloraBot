import 'package:florabot/home.dart';
import 'package:florabot/login.dart';
import 'package:florabot/sign_up_screen.dart';
import 'package:flutter/material.dart';
import 'package:marquee/marquee.dart';
import 'package:firebase_auth/firebase_auth.dart';


class WelcomePage extends StatefulWidget {
  const WelcomePage({super.key});

  @override
  State<WelcomePage> createState() => _WelcomePageState();
}

class _WelcomePageState extends State<WelcomePage> {
  final FirebaseAuth _auth = FirebaseAuth.instance;
  bool loading = true;

  checkUser() async {
    await Future.delayed(Duration(milliseconds: 200)); // Simulate a delay for splash effect
    if(_auth.currentUser != null){
      Navigator.of(context).pushReplacement(
        MaterialPageRoute(builder: (context) => HomeScreen())
      );
    }else{
      setState(() {
        loading = false;
      });
    }
  }
  

  @override
  void initState() {
checkUser();   
 super.initState();
  }
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.white,
      body: loading?  Center(
        child: Image.asset(
                  'images/logo.png',
                  height: 250,
                  width: 250,
                ),
      ): Stack(
        children: [
          Positioned(
            bottom: 0,
            left: -100,
            child: Opacity(
              opacity: 0.3,
              child: Image.asset(
                'images/pla.png',
                height: 500,
                width: 500,
              ),
            ),
          ),
          Column(
            children: [
              Container(
                height: 40,
                color: Color.fromRGBO(132, 190, 7, 1),
                child: Marquee(
                  text: " FloraBot: The Future of Agriculture        " * 10,
                  style: const TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                    color: Colors.white,
                  ),
                  scrollAxis: Axis.horizontal,
                  blankSpace: 20.0,
                  velocity: 50.0,
                  pauseAfterRound: Duration(seconds: 1),
                  startPadding: 10.0,
                  accelerationDuration: Duration(seconds: 1),
                  accelerationCurve: Curves.linear,
                  decelerationDuration: Duration(seconds: 1),
                  decelerationCurve: Curves.easeOut,
                ),
              ),
              Expanded(
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Image.asset('images/logo.png', width: 400), 
                    const SizedBox(height: 30),
                    GestureDetector(
                      onTap: () {
                        Navigator.of(context).push(
                            MaterialPageRoute(builder: (context) => Login()));
                      },
                      child: Container(
                        width: 300,
                        height: 50,
                        decoration: BoxDecoration(
                          color: Color.fromRGBO(132, 190, 7, 1),
                          borderRadius: BorderRadius.circular(20),
                        ),
                        child: Center(
                          child: Text(
                            "Log in",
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
                    const SizedBox(height: 15),
                    InkWell(
                      onTap: () {
                        Navigator.of(context).push(
                            MaterialPageRoute(builder: (context) => SignUpScreen()));
                      },
                      child: const Text(
                        "Sign up",
                        style: TextStyle(
                          fontFamily: 'Oswald',
                          fontSize: 18,
                          fontWeight: FontWeight.normal,
                          color: Color.fromRGBO(132, 190, 7, 1),
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }
}
