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

        static_lines = [
            pymunk.Segment(space.static_body, Vec2d(container_left, container_top), Vec2d(container_left, container_bottom), 1.0),
            pymunk.Segment(space.static_body, Vec2d(container_right, container_top), Vec2d(container_right, container_bottom), 1.0),
            pymunk.Segment(space.static_body, Vec2d(container_left, container_bottom), Vec2d(container_right, container_bottom), 1.0),
        ]
        space.add(*static_lines)

        ticks_to_next_ball = 10
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_p:
                    pygame.image.save(screen, "point_query.png")

            ticks_to_next_ball -= 1
            if ticks_to_next_ball <= 0:
                ticks_to_next_ball = 100
                radius = 25
                body = pymunk.Body()
                x = random.randint(115, 350)
                body.position = x, 200
                shape = pymunk.Circle(body, radius)
                shape.density = 10
                shape.color = pygame.Color("lightgrey")
                space.add(body, shape)
                balls.append(shape)

            ### Clear screen
            screen.fill(pygame.Color("white"))

            ### Draw stuff
            space.debug_draw(draw_options)

            balls_to_remove = []
            for ball in balls:
                if ball.body.position.y > 400:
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