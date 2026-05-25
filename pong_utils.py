from fontTools.ttLib import TTFont
import math
import turtle as trtl

class Paddle(trtl.Turtle):
    ''' Constants '''
    # Colors
    _PADDLE_COLOR = "white"

    # Speed
    _MOVEMENT_SPEED = 20

    # Shape
    global PADDLE_HEIGHT, PADDLE_WIDTH
    PADDLE_HEIGHT = 40
    PADDLE_WIDTH = 10

    _PADDLE_SHAPE = ((-PADDLE_HEIGHT,PADDLE_WIDTH),(PADDLE_HEIGHT,PADDLE_WIDTH),
                     (PADDLE_HEIGHT,-PADDLE_WIDTH),(-PADDLE_HEIGHT,-PADDLE_WIDTH))

    ''' Special '''
    def __init__(self):
        super().__init__()
        trtl.register_shape("paddle", self._PADDLE_SHAPE)

        self.hideturtle()
        self.color(self._PADDLE_COLOR)
        self.shape("paddle")
        self.penup()

    def up(self):
        if (self.ycor() <= trtl.window_height() / 2):
            self.sety(self.ycor() + self._MOVEMENT_SPEED)

    def down(self):
        if (self.ycor() >= -trtl.window_height() / 2):
            self.sety(self.ycor() - self._MOVEMENT_SPEED)

class PongWindow():
    ''' Constants '''
    # Colors
    _BACKGROUND_COLOR = "black"

    # Game status
    _GAME_ACTIVE = False

    # Paddle positioning
    _LEFT_PADDLE_INDEX = 0
    _PADDLE_SHIFT = 1.25 # Product used to determine how much to shift paddle left or right
    _RIGHT_PADDLE_INDEX = 1
    _WRITER_SHIFT = 0.9 # Product used to determine how much to shift writer up

    # Window dimensions
    global DISPLAY_HEIGHT, DISPLAY_WIDTH, DISPLAY_MIDPOINT_X, DISPLAY_MIDPOINT_Y
    DISPLAY_HEIGHT = 300
    DISPLAY_WIDTH = 400

    DISPLAY_MIDPOINT_X = DISPLAY_WIDTH / 2
    DISPLAY_MIDPOINT_Y = DISPLAY_HEIGHT / 2

    ''' Special '''
    def __init__(self):
        self._wn = trtl.Screen()
        self.tracer(0)
        self.bgcolor(self._BACKGROUND_COLOR)
        self.setup(DISPLAY_WIDTH, DISPLAY_HEIGHT)

    # Give PongWindow instance standard trtl.Screen() attributes
    def __getattr__(self, name):
        return getattr(self._wn, name)

    ''' Procedures '''   
    def begin_game(self):
        self._GAME_ACTIVE = True

    def end_game(self):
        trtl.bye()

    def fullscreen(self):
        self.setup(width=1.0, height=1.0) # Prepare 100% fullscreen for all height and width
        root = self.getcanvas().master # Access Tk root window of trtl
        root.attributes("-fullscreen", True)

    def get_game_status(self):
        return self._GAME_ACTIVE

    def reset_game(self, ball, left_paddle, right_paddle, writer):
        ball.goto(0, 0)

        left_paddle.goto(-300, 0)
        right_paddle.goto(300, 0)

        writer.clear()

        self.set_paddles(left_paddle, right_paddle)

        writer._left_paddle_score = 0
        writer._right_paddle_score = 0

        writer.display_score()
        writer.display_message("Welcome")

    def set_game_status(self, game_status):
        self._GAME_ACTIVE = game_status

    def __set_left(self, left_paddle):
        left_shift_x = -DISPLAY_MIDPOINT_X - (DISPLAY_WIDTH * self._PADDLE_SHIFT)
        left_paddle.goto(left_shift_x, left_paddle.ycor())

    def __set_right(self, right_paddle):
        right_shift_x = DISPLAY_MIDPOINT_X + (DISPLAY_WIDTH * self._PADDLE_SHIFT)
        right_paddle.goto(right_shift_x, right_paddle.ycor())

    def set_paddles(self, *paddles):
        for paddle in paddles:
            paddle.penup()

            if paddles.index(paddle) == self._LEFT_PADDLE_INDEX:
                self.__set_left(paddle)
            else:
                self.__set_right(paddle)
                            
            paddle.showturtle()

    def set_writer(self, writer):
        writer.penup()

        upwards_shift_y = DISPLAY_MIDPOINT_Y + (DISPLAY_HEIGHT * self._WRITER_SHIFT)
        writer.goto(writer.xcor(), upwards_shift_y)
                        
        writer.pendown()
        writer.showturtle()

class Ball(trtl.Turtle):
    ''' Constants '''
    # Ball movement
    _MAX_SPEED = 10

    # Collision
    _COLLISION_ADJUSTMENT = 15
    _MAX_ANGLE = math.radians(90) # Max angle that ball can hit paddle at is perpendicular

    # Colors
    _BALL_COLOR = "white"

    # Shape
    _BALL_SHAPE = "circle"

    ''' Special '''
    def __init__(self):
        super().__init__()

        # Ball movement
        self.horizontal_velocity = self._MAX_SPEED
        self.vertical_velocity = 0

        self.color(self._BALL_COLOR)
        self.shape(self._BALL_SHAPE)
        self.penup()

        # Collision
        self._WINDOW_HEIGHT = trtl.window_height() 
        self._WINDOW_WIDTH = trtl.window_width()

        self._BOTTOM_BOUNDARY = -self._WINDOW_HEIGHT / 2
        self._TOP_BOUNDARY = self._WINDOW_HEIGHT / 2

    ''' Procedures '''
    def check_pos(self, left_paddle_xcor, right_paddle_xcor, left_paddle_ycor, right_paddle_ycor):
        # Collision
        self._WINDOW_HEIGHT = trtl.window_height() 
        self._WINDOW_WIDTH = trtl.window_width()

        self._BOTTOM_BOUNDARY = -self._WINDOW_HEIGHT / 2
        self._LEFT_BOUNDARY = -self._WINDOW_WIDTH / 2
        self._RIGHT_BOUNDARY = self._WINDOW_WIDTH / 2
        self._TOP_BOUNDARY = self._WINDOW_HEIGHT / 2
        
        within_left_paddle_y = self.ycor() >= (left_paddle_ycor - PADDLE_HEIGHT) and self.ycor() <= (left_paddle_ycor + PADDLE_HEIGHT)
        within_right_paddle_y = self.ycor() >= (right_paddle_ycor - PADDLE_HEIGHT) and self.ycor() <= (right_paddle_ycor + PADDLE_HEIGHT)
        ball_collided_left = self.xcor() <= left_paddle_xcor + PADDLE_HEIGHT - self._COLLISION_ADJUSTMENT and within_left_paddle_y
        ball_collided_right = self.xcor() >= right_paddle_xcor - PADDLE_HEIGHT + self._COLLISION_ADJUSTMENT and within_right_paddle_y

        if ball_collided_left or ball_collided_right:
            if ball_collided_left:
                paddle_y = left_paddle_ycor
                self.horizontal_velocity = abs(self.horizontal_velocity)
            else:
                paddle_y = right_paddle_ycor
                self.horizontal_velocity = -abs(self.horizontal_velocity)

            intersection_norm = (self.ycor() - paddle_y) / (PADDLE_HEIGHT / 2) # Between -1 and 1  
            angle = intersection_norm * self._MAX_ANGLE
            self.vertical_velocity = math.sin(angle) * self._MAX_SPEED

        if self.xcor() <= self._LEFT_BOUNDARY:
            self.__reset_ball("Left")
            return "Right"

        elif self.xcor() >= self._RIGHT_BOUNDARY:
            self.__reset_ball("Right")
            return "Left"
        
        if self.ycor() >= self._TOP_BOUNDARY:
            self.vertical_velocity = -abs(self.vertical_velocity)
        elif self.ycor() <= self._BOTTOM_BOUNDARY:
            self.vertical_velocity = abs(self.vertical_velocity)

        return None

    def get_velocity(self):
        return (self.horizontal_velocity, self.vertical_velocity)

    def move_ball(self):
        self.setx(self.xcor() + self.horizontal_velocity)
        self.sety(self.ycor() + self.vertical_velocity)

    def __reset_ball(self, miss_type):
        self.goto(0,0)
        self.vertical_velocity = 0

        if (miss_type == "Left"):
            self.horizontal_velocity = -self._MAX_SPEED
        elif (miss_type == "Right"):
            self.horizontal_velocity = self._MAX_SPEED

class Writer(trtl.Turtle):
    ''' Constants '''
    # Messages
    _MESSAGES_PATH = "/home/zen/Desktop/Projects/py_programs/img_proc/messages.txt" # TODO: Change for Rasp Pi
    _MESSAGES_FILE = open(_MESSAGES_PATH, "r")
    _MESSAGES = [word for line in _MESSAGES_FILE for word in line.split("\t")]

    _LEFT_WON_INDEX = 1
    _LEFT_WON_MESSAGE = _MESSAGES[_LEFT_WON_INDEX].strip()
    _RIGHT_WON_INDEX = 2
    _RIGHT_WON_MESSAGE = _MESSAGES[_RIGHT_WON_INDEX].strip()
    _WELCOME_MESSAGE_INDEX = 0
    _WELCOME_MESSAGE = _MESSAGES[_WELCOME_MESSAGE_INDEX].strip()

    # Score
    _MAX_SCORE = 11
    _SCORE_SPACING = "\t\t\t\t"

    ''' Special '''
    def __init__(self):
        super().__init__()

        self.color("white")
        self.hideturtle()

        # Score
        self._left_paddle_score = 0
        self._right_paddle_score = 0

        # TODO: Set up external font correctly for turtle
        # self._PRESS_START_2P_PATH = "/home/zen/Desktop/Projects/py_programs/img_proc/PressStart2P-Regular.ttf"
        # self._PRESS_START_2P_FONT = TTFont(self._PRESS_START_2P_PATH)

        # self._MESSAGE_FONT = (self._PRESS_START_2P_FONT, 25)
        # self._SCORE_FONT = (self._PRESS_START_2P_FONT, 50, "bold")

        self._MESSAGE_FONT = ("Arial", 25)
        self._SCORE_FONT = ("Arial", 50, "bold")
        
    ''' Procedures '''
    def display_message(self, message_type):
        if message_type == "Welcome":
            self.write(self._WELCOME_MESSAGE, align="center", font=self._MESSAGE_FONT)
        elif message_type == "Left Wins":
            self.write(self._WELCOME_MESSAGE, align="center", font=self._MESSAGE_FONT)
        elif message_type == "Right Wins":
            self.write(self._WELCOME_MESSAGE, align="center", font=self._MESSAGE_FONT)

    def display_score(self):
        self.clear()

        score = f"{self._left_paddle_score} {self._SCORE_SPACING} {self._right_paddle_score}"
        self.write(score, align="center", font=self._SCORE_FONT)
        self.hideturtle()

    def increase_score(self, score_receiver):
        if score_receiver == "Left":
            self._left_paddle_score += 1
            self.display_score()
        elif score_receiver == "Right":
            self._right_paddle_score += 1
            self.display_score()

        if self._left_paddle_score == self._MAX_SCORE:
            self.write(self._LEFT_WON_MESSAGE, align="center", font=self._MESSAGE_FONT)
            
            return False
        
        elif self._right_paddle_score == self._MAX_SCORE:
            self.write(self._RIGHT_WON_MESSAGE, align="center", font=self._MESSAGE_FONT)

            return False

        return True