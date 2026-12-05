"""DO NOT MODIFY THIS FILE"""

import json

from socketserver import StreamRequestHandler

from communication.util.logger import logger

MAX_REQUEST_SIZE = 65536 # bytes

class TCPHandler(StreamRequestHandler):

    timeout = 5 # seconds a client has to send its request, so a silent connection can't block the server

    def handle(self) -> None:
        """
        A TCP handler responsible for addressing the TCP queries. The requests sent by a client are handled here.
        The client must send a JSON with a field called 'command' and other fields depending on the command, ended
        by a newline.
        
        Commands:
            - add_team: adds a team to the competition. 
                Args: The JSON must contain the fields 'team' and 'hikers'.
                Returns: True if the team was added successfully, False otherwise.
                Example: {"command": "add_team", "team": "team1", "hikers": ["hiker1", "hiker2"]}
            
            - end_registration: ends the registration phase. 
                Args: The JSON does not need any other field.
                Returns: True if the registration phase was ended successfully, False otherwise.
                Example: {"command": "end_registration"}
            
            - walk: registers the directions and speeds directed by a team. 
                Args: The JSON must contain the fields 'team' and 'directions'. 'directions' has one entry per hiker
                    that hasn't reached the summit: its direction in radians and its speed (from 0 to the maximum).
                Returns: True if the directions were registered successfully, False otherwise.
                Example:
                {
                    "command": "walk",
                    "team": "team1",
                    "directions": {
                        "hiker1": {"direction": 0, "speed": 50},
                        "hiker2": {"direction": 3.14, "speed": 50}
                    }
                }
            
            - get_data: returns the data of the competition.
                Args: The JSON does not need any other field.
                Returns: A JSON with the following fields:
                    {
                        "team_name": {
                            "hiker1": {
                                "x": (float),
                                "y": (float),
                                "z": (float),
                                "inclinacion_x": (float),
                                "inclinacion_y": (float),
                                "cima": (bool)
                            }
                    }
                Example: {"command": "get_data"}

            - is_over: returns True if the competition is over.
                Args: The JSON does not need any other field.
                Returns: True if the competition is over, False otherwise.
                Example: {"command": "is_over"}

            - is_registering_teams: returns True if the competition is registering teams.
                Args: The JSON does not need any other field.
                Returns: True if the competition is registering teams, False otherwise.
                Example: {"command": "is_registering_teams"}

            - get_mountain: returns the name of the mountain.
                Args: The JSON does not need any other field.
                Returns: The mountain's class name as plain text, e.g. EasyMountain.
                Example: {"command": "get_mountain"}

        """


        try:
            # The client ends each request with a newline, so read up to it: one recv() can return part of a request
            self.data = json.loads(self.rfile.readline(MAX_REQUEST_SIZE).decode('utf-8'))
            command = self.data['command']
        except (OSError, UnicodeDecodeError, json.JSONDecodeError, TypeError, KeyError):
            logger.warning('Invalid request: it must be a line of JSON with a command. It will be ignored.')
            return

        logger.debug(f"Received request")
        logger.debug(f"Received data: {self.data}")
        
        if command == 'add_team':
            try:
                ans = self.server.base_station.add_team(self.data['team'], self.data['hikers'])
            except RuntimeError as e:
                ans = False
        elif command == 'end_registration':
            try:
                ans = self.server.base_station.finish_team_registration()
            except RuntimeError as e:
                ans = False
        elif command == 'walk':
            try:
                ans = self.server.base_station.register_team_directions(self.data['team'], self.data['directions'])
            except (RuntimeError, ValueError) as e:
                ans = False
        elif command == 'get_data':
            ans = self.server.base_station.get_data()
        elif command == 'is_over':
            ans = not self.server.base_station.is_competition_ongoing()
        elif command == 'is_registering_teams':
            ans = self.server.base_station.is_registering_teams()
        elif command == 'get_mountain':
            ans = self.server.base_station.get_mountain()
        else:
            logger.debug(f"Unknown command: {command}")
            ans = 'NACK'

        logger.debug(f"Answer data: {ans}")
        if type(ans) == dict:
            self.request.sendall(bytes(json.dumps(ans), encoding='utf-8'))
        else:
            self.request.sendall(bytes(str(ans), encoding='utf-8'))