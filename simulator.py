import random
import sys

import pygame

import pymunk
import pymunk.pygame_util
from pymunk import Vec2d

class Simulator:
    def __init__(self):
        pass

    def run(self):
        pygame.init()

        width, height = 600, 600
        screen = pygame.display.set_mode((width, height))
        center = width / 2, height / 2
        clock = pygame.time.Clock()
        running = True

        ### Physics stuff
        space = pymunk.Space()
        space.gravity = Vec2d(0.0, 900.0)
        draw_options = pymunk.pygame_util.DrawOptions(screen)
        ## Balls
        balls = []

        ### walls
        container_width = 200
        container_height = 500
        container_left = center[0] - container_width / 2
        container_right = center[0] + container_width / 2
        container_top = center[1] - container_height / 2
        container_bottom = center[1] + container_height / 2

        friction = 0.5

        static_lines = [
            pymunk.Segment(space.static_body, Vec2d(container_left, container_top), Vec2d(container_left, container_bottom), 1.0),
            pymunk.Segment(space.static_body, Vec2d(container_right, container_top), Vec2d(container_right, container_bottom), 1.0),
            pymunk.Segment(space.static_body, Vec2d(container_left, container_bottom), Vec2d(container_right, container_bottom), 1.0),
        ]
        space.add(*static_lines)

        for line in static_lines:
            line.friction = friction

        pegs = [10] * 18 + [15] * 18 + [20] * 18 
        random.shuffle(pegs)

        max_ball_radius = 20
        ball_tick_spacing = 10
        ticks_to_next_ball = ball_tick_spacing
        current_ball = 0
        added_snapper = False

        while running:
            if ticks_to_next_ball <= 0 and current_ball < len(pegs):
                radius = pegs[current_ball]
                body = pymunk.Body()
                x = random.randint(container_left + max_ball_radius, container_right - max_ball_radius)
                body.position = x, 20
                shape = pymunk.Circle(body, radius)
                shape.density = 10
                shape.friction = friction

                color = None
                if radius == 10:
                    color = "orange"
                elif radius == 15:
                    color = "blue"
                else:
                    color = "red"

                shape.color = pygame.Color(color)
                space.add(body, shape)
                balls.append(shape)
                current_ball += 1

                if current_ball == len(pegs):
                    ticks_to_next_ball = 40
                else:
                    ticks_to_next_ball = ball_tick_spacing

            ticks_to_next_ball -= 1

            if current_ball >= len(pegs) and not added_snapper and ticks_to_next_ball <= 0:
                # Add a rectangle that sits on top of the container
                rect_width, rect_height = container_width - 5, 20
                rect_x, rect_y = center[0] - rect_width / 2, container_top
                body = pymunk.Body(mass=10, moment=float('inf'))
                body.position = rect_x + rect_width / 2, rect_y + rect_height / 2
                shape = pymunk.Poly.create_box(body, (rect_width, rect_height))
                shape.color = pygame.Color("grey")
                space.add(body, shape)
                shape.friction = friction
                added_snapper = True

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pos = pymunk.pygame_util.get_mouse_pos(screen)
                    max_distance = 50
                    info = space.point_query_nearest(mouse_pos, max_distance, pymunk.ShapeFilter())
                    if info is not None and isinstance(info.shape, pymunk.Circle):
                        space.remove(info.shape, info.shape.body)
                        balls.remove(info.shape)

            ### Clear screen
            screen.fill(pygame.Color("white"))

            ### Draw stuff
            space.debug_draw(draw_options)

            balls_to_remove = []
            for ball in balls:
                if ball.body.position.y > height - 10:
                    balls_to_remove.append(ball)

            for ball in balls_to_remove:
                space.remove(ball, ball.body)
                balls.remove(ball)

            mouse_pos = pymunk.pygame_util.get_mouse_pos(screen)
            max_distance = 50
            info = space.point_query_nearest(mouse_pos, max_distance, pymunk.ShapeFilter())
            if info is not None and isinstance(info.shape, pymunk.Circle):
                r = info.shape.radius + 4
                p = pymunk.pygame_util.to_pygame(info.shape.body.position, screen)
                pygame.draw.circle(screen, pygame.Color("red"), p, int(r), 2)

            ### Update physics
            dt = 1.0 / 60.0
            for x in range(1):
                space.step(dt)

            ### Flip screen
            pygame.display.flip()
            clock.tick(50)
            pygame.display.set_caption("fps: " + str(clock.get_fps()))



if __name__ == "__main__":
    simulator = Simulator()
    simulator.run()