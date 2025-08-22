import random
import sys

import pygame

import pymunk
import pymunk.pygame_util
from pymunk import Vec2d

class Simulator:
    def __init__(self):
        pygame.init()
        self.width, self.height = 600, 600
        self.center = self.width / 2, self.height / 2
        self.screen = pygame.display.set_mode((self.width, self.height))
        self.clock = pygame.time.Clock()

    def setup_game(self, render=False):
        running = True

        ### Physics stuff
        self.space = pymunk.Space()
        self.space.gravity = Vec2d(0.0, 900.0)
        self.draw_options = pymunk.pygame_util.DrawOptions(self.screen)
        ## Balls
        self.balls = []

        ### walls
        container_width = 200
        container_height = 500
        container_left = self.center[0] - container_width / 2
        container_right = self.center[0] + container_width / 2
        container_top = self.center[1] - container_height / 2
        container_bottom = self.center[1] + container_height / 2

        friction = 0.5

        static_lines = [
            pymunk.Segment(self.space.static_body, Vec2d(container_left, container_top), Vec2d(container_left, container_bottom), 1.0),
            pymunk.Segment(self.space.static_body, Vec2d(container_right, container_top), Vec2d(container_right, container_bottom), 1.0),
            pymunk.Segment(self.space.static_body, Vec2d(container_left, container_bottom), Vec2d(container_right, container_bottom), 1.0),
        ]
        self.space.add(*static_lines)

        for line in static_lines:
            line.friction = friction

        pegs = [10] * 18 + [15] * 18 + [20] * 18 
        random.shuffle(pegs)

        max_ball_radius = 20
        ball_tick_spacing = 10
        ticks_to_next_addition = ball_tick_spacing
        current_ball = 0
        self.snapper = None 

        while running:
            if ticks_to_next_addition <= 0 and current_ball < len(pegs):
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
                self.space.add(body, shape)
                self.balls.append(shape)
                current_ball += 1

                if current_ball == len(pegs):
                    ticks_to_next_addition = 40
                else:
                    ticks_to_next_addition = ball_tick_spacing

            ticks_to_next_addition -= 1

            if current_ball >= len(pegs) and not self.snapper and ticks_to_next_addition <= 0:
                # Add a rectangle that sits on top of the container
                rect_width, rect_height = container_width - 5, 20
                rect_x, rect_y = self.center[0] - rect_width / 2, container_top
                body = pymunk.Body(mass=10, moment=float('inf'))
                body.position = rect_x + rect_width / 2, rect_y + rect_height / 2
                shape = pymunk.Poly.create_box(body, (rect_width, rect_height))
                shape.color = pygame.Color("grey")
                self.space.add(body, shape)
                shape.friction = friction
                self.snapper = shape
                ticks_to_next_addition = 200
            
            if current_ball >= len(pegs) and self.snapper and ticks_to_next_addition <= 0:
                running = False

            if render:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        running = False
                    elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.type == pygame.MOUSEBUTTONDOWN:
                        mouse_pos = pymunk.pygame_util.get_mouse_pos(self.screen)
                        max_distance = 50
                        info = self.space.point_query_nearest(mouse_pos, max_distance, pymunk.ShapeFilter())
                        if info is not None and isinstance(info.shape, pymunk.Circle):
                            self.space.remove(info.shape, info.shape.body)
                            self.balls.remove(info.shape)

                self.screen.fill(pygame.Color("white"))
                self.space.debug_draw(self.draw_options)

                mouse_pos = pymunk.pygame_util.get_mouse_pos(self.screen)
                max_distance = 50
                info = self.space.point_query_nearest(mouse_pos, max_distance, pymunk.ShapeFilter())
                if info is not None and isinstance(info.shape, pymunk.Circle):
                    r = info.shape.radius + 4
                    p = pymunk.pygame_util.to_pygame(info.shape.body.position, self.screen)
                    pygame.draw.circle(self.screen, pygame.Color("red"), p, int(r), 2)

                pygame.display.flip()
                self.clock.tick(50)
                pygame.display.set_caption("fps: " + str(self.clock.get_fps()))

            dt = 1.0 / 60.0
            self.space.step(dt)



if __name__ == "__main__":
    simulator = Simulator()
    simulator.setup_game(render=True)