#!/bin/bash

# Market Breadth Docker 环境管理脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 全局变量
DATA_MODE="shared"  # 默认共享模式
COMPOSE_FILE="docker-compose.generated.yml"

# 打印彩色信息
print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# 检查Docker环境
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker 未安装，请先安装 Docker"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose 未安装，请先安装 Docker Compose"
        exit 1
    fi
    
    if ! docker info &> /dev/null; then
        print_error "Docker 服务未启动，请先启动 Docker"
        exit 1
    fi
    
    print_success "Docker 环境检查通过"
}

# 显示帮助信息
show_help() {
    echo "Market Breadth Docker 环境管理工具"
    echo ""
    echo "使用方法:"
    echo "  $0 [命令] [选项] [--data-mode=MODE]"
    echo ""
    echo "命令:"
    echo "  start          启动所有服务"
    echo "  stop           停止所有服务"
    echo "  restart        重启所有服务"
    echo "  status         查看服务状态"
    echo "  logs           查看服务日志"
    echo "  build          重新构建镜像"
    echo "  clean          清理资源（保留数据）"
    echo "  reset          完全重置（删除所有数据）"
    echo "  health         检查服务健康状态"
    echo "  backup         备份数据"
    echo "  restore        恢复数据"
    echo "  config         生成Docker配置"
    echo ""
    echo "选项:"
    echo "  -f, --follow   跟踪日志输出"
    echo "  -d, --detach   后台运行"
    echo "  --no-cache     构建时不使用缓存"
    echo "  --data-mode=MODE   数据模式: shared(默认)|isolated"
    echo "  -h, --help     显示帮助信息"
    echo ""
    echo "数据模式:"
    echo "  shared         与本地脚本共享数据库 (默认)"
    echo "  isolated       使用独立的Docker数据卷"
    echo ""
    echo "示例:"
    echo "  $0 start                      # 使用默认模式启动"
    echo "  $0 start --data-mode=shared   # 明确指定共享模式"
    echo "  $0 start --data-mode=isolated # 使用隔离模式启动"
    echo "  $0 config shared              # 生成共享模式配置"
    echo "  $0 logs -f                    # 实时查看所有日志"
    echo "  $0 build --no-cache           # 不使用缓存重新构建"
}

# 生成配置文件
generate_config() {
    print_info "生成 Docker 配置文件..."
    print_info "数据模式: $DATA_MODE"
    
    if ! ./docker-config.sh "$DATA_MODE"; then
        print_error "配置文件生成失败"
        exit 1
    fi
    
    print_success "配置文件生成完成: $COMPOSE_FILE"
}

# 启动服务
start_services() {
    print_info "启动 Market Breadth 服务..."
    
    # 生成配置文件
    generate_config
    
    # 检查端口占用
    if lsof -i :3000 &> /dev/null; then
        print_warning "端口 3000 被占用，可能会导致启动失败"
    fi
    
    docker-compose -f "$COMPOSE_FILE" up -d
    
    print_success "服务启动命令已执行"
    print_info "等待服务健康检查..."
    
    # 等待服务启动
    sleep 10
    check_health
}

# 停止服务
stop_services() {
    print_info "停止 Market Breadth 服务..."
    # 如果配置文件存在，使用指定配置文件
    if [ -f "$COMPOSE_FILE" ]; then
        docker-compose -f "$COMPOSE_FILE" stop
    else
        docker-compose stop
    fi
    print_success "所有服务已停止"
}

# 重启服务
restart_services() {
    print_info "重启 Market Breadth 服务..."
    # 生成配置文件
    generate_config
    
    if [ -f "$COMPOSE_FILE" ]; then
        docker-compose -f "$COMPOSE_FILE" restart
    else
        docker-compose restart
    fi
    print_success "所有服务已重启"
    sleep 5
    check_health
}

# 查看服务状态
show_status() {
    print_info "服务状态:"
    if [ -f "$COMPOSE_FILE" ]; then
        docker-compose -f "$COMPOSE_FILE" ps --format "table {{.Name}}\t{{.Status}}\t{{.Health}}\t{{.Ports}}"
    else
        docker-compose ps --format "table {{.Name}}\t{{.Status}}\t{{.Health}}\t{{.Ports}}"
    fi
}

# 查看日志
show_logs() {
    local service=""
    local follow=false
    
    # 解析参数
    while [[ $# -gt 0 ]]; do
        case $1 in
            -f|--follow)
                follow=true
                shift
                ;;
            backend|frontend)
                service=$1
                shift
                ;;
            *)
                print_error "未知参数: $1"
                return 1
                ;;
        esac
    done
    
    local compose_cmd="docker-compose"
    if [ -f "$COMPOSE_FILE" ]; then
        compose_cmd="docker-compose -f $COMPOSE_FILE"
    fi
    
    if [ "$follow" = true ]; then
        if [ -n "$service" ]; then
            print_info "实时查看 $service 服务日志... (Ctrl+C 退出)"
            $compose_cmd logs -f "$service"
        else
            print_info "实时查看所有服务日志... (Ctrl+C 退出)"
            $compose_cmd logs -f
        fi
    else
        if [ -n "$service" ]; then
            print_info "显示 $service 服务日志:"
            $compose_cmd logs "$service"
        else
            print_info "显示所有服务日志:"
            $compose_cmd logs
        fi
    fi
}

# 构建镜像
build_images() {
    local no_cache=false
    
    # 解析参数
    while [[ $# -gt 0 ]]; do
        case $1 in
            --no-cache)
                no_cache=true
                shift
                ;;
            *)
                print_error "未知参数: $1"
                return 1
                ;;
        esac
    done
    
    # 生成配置文件
    generate_config
    
    print_info "构建 Docker 镜像..."
    
    local compose_cmd="docker-compose"
    if [ -f "$COMPOSE_FILE" ]; then
        compose_cmd="docker-compose -f $COMPOSE_FILE"
    fi
    
    if [ "$no_cache" = true ]; then
        $compose_cmd build --no-cache
    else
        $compose_cmd build
    fi
    
    print_success "镜像构建完成"
}

# 清理资源
clean_resources() {
    print_warning "这将停止并删除容器，但保留数据卷"
    read -p "确认继续吗? (y/N): " confirm
    
    if [[ $confirm =~ ^[Yy]$ ]]; then
        print_info "清理容器和网络..."
        
        local compose_cmd="docker-compose"
        if [ -f "$COMPOSE_FILE" ]; then
            compose_cmd="docker-compose -f $COMPOSE_FILE"
        fi
        
        $compose_cmd down
        docker system prune -f
        print_success "清理完成，数据已保留"
    else
        print_info "操作已取消"
    fi
}

# 完全重置
reset_all() {
    print_error "⚠️  危险操作：这将删除所有容器、网络和数据！"
    print_warning "所有数据库数据都会丢失！"
    read -p "确认要完全重置吗? 请输入 'YES' 确认: " confirm
    
    if [[ $confirm == "YES" ]]; then
        print_info "完全重置中..."
        
        local compose_cmd="docker-compose"
        if [ -f "$COMPOSE_FILE" ]; then
            compose_cmd="docker-compose -f $COMPOSE_FILE"
        fi
        
        $compose_cmd down -v
        docker system prune -a -f
        docker volume prune -f
        print_success "完全重置完成"
    else
        print_info "操作已取消"
    fi
}

# 检查健康状态
check_health() {
    print_info "检查服务健康状态..."
    
    local compose_cmd="docker-compose"
    if [ -f "$COMPOSE_FILE" ]; then
        compose_cmd="docker-compose -f $COMPOSE_FILE"
    fi
    
    # 检查后端健康状态
    if $compose_cmd exec -T backend python -c "import requests; requests.get('http://localhost:8000/api/system/status')" &> /dev/null; then
        print_success "后端服务健康"
    else
        print_warning "后端服务可能未就绪"
    fi
    
    # 检查前端健康状态
    if curl -sf http://localhost:3000/api/system/status &> /dev/null; then
        print_success "前端服务健康"
        print_info "应用访问地址: http://localhost:3000"
    else
        print_warning "前端服务可能未就绪"
    fi
}

# 备份数据
backup_data() {
    local backup_file="backup-$(date +%Y%m%d-%H%M%S).tar.gz"
    
    print_info "创建数据备份..."
    docker run --rm \
        -v breath_claude_backend_data:/data \
        -v "$(pwd)":/backup \
        alpine tar czf "/backup/$backup_file" -C /data .
    
    print_success "备份创建完成: $backup_file"
}

# 恢复数据
restore_data() {
    local backup_files=(backup-*.tar.gz)
    
    if [ ${#backup_files[@]} -eq 0 ] || [ ! -f "${backup_files[0]}" ]; then
        print_error "未找到备份文件"
        return 1
    fi
    
    print_info "可用的备份文件:"
    for i in "${!backup_files[@]}"; do
        echo "  $((i+1)). ${backup_files[i]}"
    done
    
    read -p "请选择要恢复的备份文件编号: " choice
    
    if [[ $choice =~ ^[0-9]+$ ]] && [ $choice -ge 1 ] && [ $choice -le ${#backup_files[@]} ]; then
        local backup_file="${backup_files[$((choice-1))]}"
        
        print_warning "这将覆盖现有数据"
        read -p "确认恢复备份 $backup_file 吗? (y/N): " confirm
        
        if [[ $confirm =~ ^[Yy]$ ]]; then
            print_info "恢复数据中..."
            docker run --rm \
                -v breath_claude_backend_data:/data \
                -v "$(pwd)":/backup \
                alpine tar xzf "/backup/$backup_file" -C /data
            
            print_success "数据恢复完成"
            print_info "请重启服务以使用恢复的数据"
        else
            print_info "操作已取消"
        fi
    else
        print_error "无效选择"
    fi
}

# 解析参数
parse_args() {
    while [[ $# -gt 0 ]]; do
        case $1 in
            --data-mode=*)
                DATA_MODE="${1#*=}"
                shift
                ;;
            --data-mode)
                DATA_MODE="$2"
                shift 2
                ;;
            -h|--help)
                show_help
                exit 0
                ;;
            *)
                # 将剩余参数传递给命令处理
                break
                ;;
        esac
    done
    
    # 验证数据模式
    if [[ "$DATA_MODE" != "shared" && "$DATA_MODE" != "isolated" ]]; then
        print_error "无效的数据模式: $DATA_MODE (支持: shared, isolated)"
        exit 1
    fi
}

# 主函数
main() {
    if [ $# -eq 0 ]; then
        show_help
        exit 0
    fi
    
    # 解析全局参数
    parse_args "$@"
    
    # 重新获取参数（去掉已解析的全局参数）
    while [[ $# -gt 0 ]]; do
        case $1 in
            --data-mode=*|--data-mode)
                if [[ $1 == --data-mode ]]; then
                    shift 2
                else
                    shift
                fi
                ;;
            -h|--help)
                shift
                ;;
            *)
                break
                ;;
        esac
    done
    
    if [ $# -eq 0 ]; then
        show_help
        exit 0
    fi
    
    # 检查Docker环境（除了help和config命令）
    if [[ $1 != "-h" ]] && [[ $1 != "--help" ]] && [[ $1 != "config" ]]; then
        check_docker
    fi
    
    case $1 in
        start)
            start_services
            ;;
        stop)
            stop_services
            ;;
        restart)
            restart_services
            ;;
        status)
            show_status
            ;;
        logs)
            shift
            show_logs "$@"
            ;;
        build)
            shift
            build_images "$@"
            ;;
        clean)
            clean_resources
            ;;
        reset)
            reset_all
            ;;
        health)
            check_health
            ;;
        backup)
            backup_data
            ;;
        restore)
            restore_data
            ;;
        config)
            shift
            if [ $# -gt 0 ]; then
                DATA_MODE="$1"
                if [[ "$DATA_MODE" != "shared" && "$DATA_MODE" != "isolated" ]]; then
                    print_error "无效的数据模式: $DATA_MODE (支持: shared, isolated)"
                    exit 1
                fi
            fi
            generate_config
            ;;
        -h|--help)
            show_help
            ;;
        *)
            print_error "未知命令: $1"
            echo ""
            show_help
            exit 1
            ;;
    esac
}

# 运行主函数
main "$@"