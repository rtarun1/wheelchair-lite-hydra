ARG BASE_IMAGE=nvidia/cuda:13.1.2-devel-ubuntu24.04
FROM $BASE_IMAGE

# basic args
ARG ROS_DISTRO=jazzy
ARG USERNAME=ubuntu
ARG USER_UID=1000
ARG USER_GID=$USER_UID

# Add the following labels
LABEL org.opencontainers.image.description="Wheelchair Lite"
LABEL org.opencontainers.image.title="Wheelchair Lite"
LABEL org.opencontainers.image.vendor="Tarun R"
LABEL org.opencontainers.image.source="https://github.com/rtarun1/wheelchair-lite-hydra"
LABEL maintainer="tarun.ramak@gmail.com"
LABEL org.opencontainers.image.licenses="MIT"

USER root

# handle default shell
SHELL ["/bin/bash", "-c"]
ENV SHELL=/bin/bash

# set ROS distro env
ENV ROS_DISTRO=$ROS_DISTRO

# setup locales
ENV LANG=C.UTF-8
ENV LC_ALL=C.UTF-8

ARG DEBIAN_FRONTEND=noninteractive
# setup timezone
RUN echo 'Asia/Kolkata' > /etc/timezone && \
    ln -sf /usr/share/zoneinfo/Asia/Kolkata /etc/localtime

# install packages
RUN apt-get update && apt-get install -q -y --no-install-recommends \
    dirmngr \
    gnupg2 \
    curl \
    ca-certificates \
    software-properties-common \
    tzdata \
    && rm -rf /var/lib/apt/lists/*

# Setup ROS Apt sources
RUN curl -L -s -f -o /tmp/ros2-apt-source.deb https://github.com/ros-infrastructure/ros-apt-source/releases/download/1.2.0/ros2-apt-source_1.2.0.noble_all.deb \
    && echo "0804d9b13db770eb87019be414cd78378835228ad5fa801fc88758596dd8f7e5 */tmp/ros2-apt-source.deb" | sha256sum --strict --check \
    && apt-get update \
    && apt-get install -y /tmp/ros2-apt-source.deb \
    && rm -f /tmp/ros2-apt-source.deb \
    && rm -rf /var/lib/apt/lists/*

# Install TensorRT 10.15.1.29 for CUDA 13.1
RUN rm -f /etc/apt/sources.list.d/cuda*.list && \
    curl -fsSLO https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2404/x86_64/cuda-keyring_1.1-1_all.deb && \
    dpkg -i cuda-keyring_1.1-1_all.deb && \
    rm -f cuda-keyring_1.1-1_all.deb && \
    apt-get update && \
    apt-get install -y --no-install-recommends \
        libnvinfer-dev=10.15.1.29-1+cuda13.1 \
        libnvinfer10=10.15.1.29-1+cuda13.1 \
        libnvinfer-headers-dev=10.15.1.29-1+cuda13.1 \
        libnvinfer-plugin-dev=10.15.1.29-1+cuda13.1 \
        libnvinfer-plugin10=10.15.1.29-1+cuda13.1 \
        libnvinfer-headers-plugin-dev=10.15.1.29-1+cuda13.1 \
        libnvonnxparsers-dev=10.15.1.29-1+cuda13.1 \
        libnvonnxparsers10=10.15.1.29-1+cuda13.1 \
        libnvinfer-bin=10.15.1.29-1+cuda13.1 && \
    rm -rf /var/lib/apt/lists/*
   
RUN apt-get update && apt-get install -y --no-install-recommends sudo \
    && rm -rf /var/lib/apt/lists/* \
    && echo "${USERNAME} ALL=(root) NOPASSWD:ALL" > /etc/sudoers.d/${USERNAME} \
    && chmod 0440 /etc/sudoers.d/${USERNAME}

USER $USERNAME
WORKDIR /home/$USERNAME

# install packages
RUN sudo apt-get update && sudo apt-get install -y --no-install-recommends \
    bash-completion \
    python3-colcon-common-extensions \
    python3-colcon-mixin \
    python3-rosdep \
    python3-argcomplete \
    python3-vcstool \
    python3-pip \
    libssl-dev \
    libusb-1.0-0-dev \
    libudev-dev \
    pkg-config \
    wget \
    cmake \
    build-essential \
    v4l-utils \
    tmux \
    nano \
    tree \
    git \
    && sudo apt-get autoremove -y \
    && sudo apt-get clean -y \
    && sudo rm -rf /var/lib/apt/lists/*

# install ros2 packages
RUN sudo apt-get update && sudo apt-get install -y --no-install-recommends \
    ros-$ROS_DISTRO-desktop \
    && sudo rm -rf /var/lib/apt/lists/*

# setup entrypoint
COPY --chmod=755 ./ros_entrypoint.sh /

ENTRYPOINT ["/ros_entrypoint.sh"]

# bootstrap rosdep
RUN sudo rosdep init && \
    rosdep update --rosdistro $ROS_DISTRO

# install ros2 packages
COPY ./rosPkgs.list /tmp/rosPkgs.list
RUN sudo apt-get update \
    && sudo apt-get -y install --no-install-recommends $(cat /tmp/rosPkgs.list) \
    && sudo rm -rf /var/lib/apt/lists/*

# setup colcon mixin and metadata
RUN colcon --log-base /dev/null mixin add default \
    https://raw.githubusercontent.com/colcon/colcon-mixin-repository/master/index.yaml && \
    colcon --log-base /dev/null mixin update && \
    colcon --log-base /dev/null metadata add default \
    https://raw.githubusercontent.com/colcon/colcon-metadata-repository/master/index.yaml && \
    colcon --log-base /dev/null metadata update

RUN echo 'source /usr/share/bash-completion/bash_completion' >> ~/.bashrc && \
    echo 'source /usr/share/colcon_argcomplete/hook/colcon-argcomplete.bash' >> ~/.bashrc && \
    echo "source /opt/ros/${ROS_DISTRO}/setup.bash" >> ~/.bashrc

# Build and install Realsense-SDK
RUN git clone --depth=1 --progress https://github.com/IntelRealSense/librealsense.git \
    && cd librealsense \
    && mkdir build && cd build \
    && cmake ../ -DFORCE_RSUSB_BACKEND=ON -DCMAKE_BUILD_TYPE=Release -DBUILD_EXAMPLES=OFF -DBUILD_GRAPHICAL_EXAMPLES=OFF -DBUILD_UNIT_TESTS=OFF \
    && make -j$(nproc) \
    && sudo make install \
    && cd ../.. \
    && sudo rm -rf librealsense

# Build and install Livox-SDK2
RUN git clone --depth=1 --progress https://github.com/Livox-SDK/Livox-SDK2 \
    && cd Livox-SDK2 \
    && mkdir build && cd build \
    && cmake .. \
    && make -j$(nproc) \
    && sudo make install -j$(nproc) \
    && cd ../.. \
    && sudo rm -rf Livox-SDK2

# Set TERM and colorful prompt in bashrc
RUN echo 'export TERM="xterm-256color"' | sudo tee -a ~/.bashrc > /dev/null && \
    echo "export PS1='\\[\\033[01;32m\\]\\u@\\h:\\[\\033[01;34m\\]\\w\\$\\[\\033[00m\\] '" | sudo tee -a ~/.bashrc > /dev/null

# handle default shell
SHELL ["/bin/bash", "-c"]