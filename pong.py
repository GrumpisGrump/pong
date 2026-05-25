import pong_utils
import pygame
import time
import threading

''' Constants '''
CONTROLLER_STATE = {
    "left_player_y": 0.0,
    "right_player_y": 0.0,
    "start": False,
    "back": False,
}

BACK_BUTTON = 6
DEADZONE = 0.2
VERTICAL_PAD = 1
START_BUTTON = 7
SCREEN_DELAY_SECONDS = 0.016 # About 60 FPS

''' Procedure '''
def init_controller():
    pygame.init()
    pygame.joystick.init()

    while pygame.joystick.get_count() < 2:
        print(f"Waiting for 2 controllers... Found {pygame.joystick.get_count()}")
        time.sleep(1)

    controller1 = pygame.joystick.Joystick(0)  # Player 1
    controller2 = pygame.joystick.Joystick(1)  # Player 2
    controller1.init()
    controller2.init()

    while True:
        pygame.event.pump()

        CONTROLLER_STATE["left_player_y"] = controller1.get_axis(VERTICAL_PAD)
        CONTROLLER_STATE["right_player_y"] = controller2.get_axis(VERTICAL_PAD)

        CONTROLLER_STATE["start"] = (
            controller1.get_button(START_BUTTON) or
            controller2.get_button(START_BUTTON)
        )
        CONTROLLER_STATE["back"] = (
            controller1.get_button(BACK_BUTTON) or
            controller2.get_button(BACK_BUTTON)
        )

        time.sleep(0.005)

# Send controller data in background so Turtle does not interfere
t = threading.Thread(target=init_controller, daemon=True)
t.start()

time.sleep(0.5)

''' Setup Game '''
ball = pong_utils.Ball()
left_paddle = pong_utils.Paddle()
right_paddle = pong_utils.Paddle()
writer = pong_utils.Writer()

wn = pong_utils.PongWindow()
wn.fullscreen()
wn.set_paddles(left_paddle, right_paddle)
wn.set_writer(writer)

writer.display_score()
writer.display_message("Welcome")

''' Begin Game '''
while True:
    wn.update()

    if CONTROLLER_STATE["start"]:
        wn.begin_game()
    elif CONTROLLER_STATE["back"]:
        wn.end_game()

    while not wn.get_game_status():
        wn.update()
        if CONTROLLER_STATE["start"]:
            wn.begin_game()
        elif CONTROLLER_STATE["back"]:
            wn.end_game()

    while wn.get_game_status():
        wn.update()

        left_y = CONTROLLER_STATE["left_player_y"]
        if left_y < -DEADZONE:
            left_paddle.up()
        elif left_y > DEADZONE:
            left_paddle.down()

        right_y = CONTROLLER_STATE["right_player_y"]
        if right_y < -DEADZONE:
            right_paddle.up()
        elif right_y > DEADZONE:
            right_paddle.down()

        ball.move_ball()
        score_type = ball.check_pos( left_paddle.xcor(), right_paddle.xcor(), left_paddle.ycor(), right_paddle.ycor())
        wn.set_game_status(writer.increase_score(score_type))

        if not wn.get_game_status():
            wn.update()
            wn.reset_game(ball, left_paddle, right_paddle, writer)

        time.sleep(SCREEN_DELAY_SECONDS)   